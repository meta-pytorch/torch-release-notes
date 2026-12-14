import argparse
import glob
import marko
import os
import re
import sys

from marko.md_renderer import MarkdownRenderer


def get_arg_parser():
    parser = argparse.ArgumentParser(
        prog='merge',
        description='Merges a directory of results .md files into a single .md file')
    parser.add_argument('-d', '--dir', required=True, action='append',
                        help='directory of result_*.md worksheets; repeat to merge '
                             'several (e.g. -d 2.16.0/todo -d 2.16.0/done)')
    parser.add_argument('-o', '--output', required=True)
    parser.add_argument('-v', '--version', default=None,
                        help='release version for the title (default: inferred from --dir)')
    parser.add_argument('--publish', '--short-links', dest='publish', action='store_true',
                        help='write the release body for publishing: PR links as #N (GitHub '
                             'renders them as links, and the body has a size limit), without '
                             'REVIEW comments or the AI-generated Highlights banner')
    return parser


# Reviewer notes that the published body drops. Reviews are optional, so
# publishing never waits for them: an unresolved REVIEW comment or an
# unreplaced Highlights proposal is published as drafted, without the note.
FULL_PR_LINK = re.compile(r'\[#(\d+)\]\(https://github\.com/pytorch/pytorch/pull/\d+\)')
REVIEW_LINE = re.compile(r'^[ \t]*<!-- REVIEW:(?:(?!-->).)*-->[ \t]*\n', re.M | re.S)
REVIEW_INLINE = re.compile(r'[ \t]*<!-- REVIEW:(?:(?!-->).)*-->', re.S)
AI_BANNER = re.compile(r'^> \*\*AI-generated proposal\.\*\*[^\n]*\n\n?', re.M)


def publish_text(text):
    text = FULL_PR_LINK.sub(r'#\1', text)
    text = REVIEW_LINE.sub('', text)
    text = REVIEW_INLINE.sub('', text)
    return AI_BANNER.sub('', text)


# GitHub's limits for a release body: 125,000 characters, and only the first
# 500 issue and PR references become links. Generating final.md fails when the
# published body would exceed either, so keeping the notes publishable is the
# release-notes owner's job rather than a check that blocks whichever reviewer
# happens to cross the line.
GITHUB_RELEASE_LIMIT = 125_000
GITHUB_LINKED_REFS = 500
AUTOLINK_REF = re.compile(r'(?<![\w/&])#\d+\b')
INLINE_CODE = re.compile(r'`[^`]*`')


def lines_outside_fences(text):
    in_fence = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith('```'):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield n, line


def count_refs(text):
    """#N references GitHub would turn into links: none in code."""
    return sum(len(AUTOLINK_REF.findall(INLINE_CODE.sub('', line))) for _, line in lines_outside_fences(text))


def area_sizes(text):
    """Characters of the release body under each area heading, summed over every section."""
    sizes, area, in_fence = {}, None, False
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith('```'):
            in_fence = not in_fence
        elif not in_fence and line.startswith('# '):
            area = None
        elif not in_fence and line.startswith('## '):
            area = line[3:].strip()
        if area:
            sizes[area] = sizes.get(area, 0) + len(line)
    return sizes


def publish_limit_errors(published):
    errors = []
    size, refs = len(published), count_refs(published)
    if size > GITHUB_RELEASE_LIMIT:
        errors.append(f"the release body is {size:,} characters, {size - GITHUB_RELEASE_LIMIT:,} over "
                      f"GitHub's {GITHUB_RELEASE_LIMIT:,}-character limit")
    if refs > GITHUB_LINKED_REFS:
        errors.append(f"the release body has {refs} PR references, and GitHub links only the first "
                      f"{GITHUB_LINKED_REFS}")
    return errors


# returns a tuple of (module name, dict of category name -> [list of commits])
def parse_result_md(md_text):
    m = marko.Markdown(parser=marko.parser.Parser, renderer=MarkdownRenderer)
    ast = m.parse(md_text)

    # pull out the module name; it should be in a single level 2 heading.
    # the worksheet preamble also uses level 2 headings for numbered instructions
    # ("## 1. ...", "## 2. ...", etc.), so filter those out.
    module_name_heading = [c for c in ast.children
                           if isinstance(c, marko.block.Heading) and c.level == 2
                           and not re.match(r'^\d+\.', c.children[0].children)]
    assert len(module_name_heading) == 1
    module_name = module_name_heading[0].children[0].children

    # get all the level 3 headings that correspond to commit categories
    headings = [(c, i) for (i, c) in enumerate(ast.children)
                if isinstance(c, marko.block.Heading) and c.level == 3]

    # each level 3 heading should have a single RawText child with children as a str
    commit_info = {}
    for h, h_child_idx in headings:
        assert len(h.children) == 1 and isinstance(h.children[0], marko.inline.RawText)
        raw_text = h.children[0]
        assert isinstance(raw_text.children, str)
        commit_category = raw_text.children.lower()

        # commits should be in a list after the heading
        # seeing the next heading before a list implies that there is no list
        commit_list = None
        for i in range(h_child_idx + 1, len(ast.children)):
            if isinstance(ast.children[i], marko.block.List):
                commit_list = ast.children[i]
                break
            elif isinstance(ast.children[i], marko.block.Heading):
                break

        # this category may be empty
        if commit_list is None:
            continue

        # render each child commit line back as markdown
        commits = [m.render(commit) for commit in commit_list.children]
        num_commits = len(commits)
        print(f'found {num_commits} commits for module {module_name} + category {commit_category}')
        commit_info[commit_category] = commits
    return module_name, commit_info


# Sorts commits primarily by category name instead of by module name
# input is per module commits:
#   dict of module_name -> {dict of category name -> [list of commits]}
# returns per category commits:
#   dict of category name -> {dict of module name -> [list of commits]}
def sort_commits_by_category(per_module_commits):
    per_category_commits = {}
    for (module_name, cat_commits) in per_module_commits.items():
        for (cat_name, cat_list) in cat_commits.items():
            if cat_name not in per_category_commits:
                per_category_commits[cat_name] = {}
            per_category_commits[cat_name][module_name] = cat_list
    return per_category_commits


def render_heading_commit(commit):
    # BC-breaking and deprecation entries are rendered as level 3 headings so
    # their headlines stand out (matches 2.6-2.8 and 2.11)
    lines = commit.rstrip("\n").split("\n")
    return "\n".join([f"### {lines[0]}"] + lines[1:])


# GitHub turns only the first 500 issue and PR references in a release into
# links; past that they render as plain text. So the published notes link at
# most three PRs per entry, and only for the sections readers check most. The
# worksheets keep every PR, most representative first.
MAX_PR_LINKS = {"bc breaking": 3, "deprecation": 3, "new features": 3}
PR_REF = r'(?:\[#\d+\]\(https://github\.com/pytorch/pytorch/pull/\d+\)|#\d+)'
PR_LINK_GROUP = re.compile(r' ?\((' + PR_REF + r'(?:,\s*' + PR_REF + r')*)\)')


def cap_pr_links(commit, max_links):
    # Only the entry's first paragraph carries its PR list ("- Summary (#1, #2)");
    # PR mentions in a BC entry's explanation or code are left alone.
    head, sep, body = commit.partition("\n\n")
    kept = 0

    def keep_first(match):
        nonlocal kept
        refs = re.findall(PR_REF, match.group(1))[:max(0, max_links - kept)]
        kept += len(refs)
        return f" ({', '.join(refs)})" if refs else ""

    return PR_LINK_GROUP.sub(keep_first, head) + sep + body


def render_commit(commit):
    # `commit` is the rendered markdown for a single list item. Emit it as a
    # bullet, indenting every continuation line by 2 spaces so nested paragraphs
    # and fenced code blocks stay part of the list item (otherwise lines like
    # "# comment" inside a code fence get parsed as top-level headings).
    lines = commit.rstrip("\n").split("\n")
    rendered = [f"- {lines[0]}"]
    for line in lines[1:]:
        rendered.append(f"  {line}" if line.strip() else "")
    return "\n".join(rendered)


def write_output(per_category_commits, output_filename, version="X.x.x", highlights="TODO"):
    # defines the order in which these are written in the output file + nicely formatted name
    # note that "docs" and "not user facing" are intentionally left out: worksheets
    # keep them for reviewers, but documentation-only changes are not published
    category_order = [
        ("bc breaking", "Backwards Incompatible Changes"),
        ("deprecation", "Deprecations"),
        ("new features", "New Features"),
        ("improvements", "Improvements"),
        ("bug fixes", "Bug Fixes"),
        ("performance", "Performance"),
        ("security", "Security"),
        ("devs", "Developers"),
    ]

    # short name -> nice name
    module_name_mapping = {
        'functorch': 'Functorch',
        'fx': 'FX',
        'autograd_frontend': 'Autograd',
        'foreach_frontend': 'Foreach',
        'mps': 'MPS',
        'onnx': 'ONNX',
        'optim': 'Optimizer',
        'optimizer_frontend': 'Optimizer Frontend',
        'sparse_frontend': 'Sparse Frontend',
        'cpp_frontend': 'C++ Frontend',
        'nn_frontend': 'torch.nn',
        'caffe2': 'Caffe2',
        'complex_frontend': 'Complex Frontend',
        'mobile': 'Mobile',
        'package': 'Package',
        'vulkan': 'Vulkan',
        'python_frontend': 'Python Frontend',
        'distributed (checkpoint)': 'Distributed Checkpointing',
        'distributed (c10d)': 'Distributed (c10d)',
        'distributed (ddp)': 'DistributedDataParallel (DDP)',
        'distributed (fsdp)': 'Distributed FSDP',
        'distributed (fsdp2)': 'Distributed FSDP2',
        'distributed (dtensor)': 'DTensor',
        'distributed (sharded)': 'Distributed Sharded',
        'distributed (symm_mem)': 'Symmetric Memory',
        'distributed (miscellaneous)': 'Distributed (Miscellaneous)',
        'distributed (pipeline)': 'Distributed Pipelining',
        'distributed (torchelastic)': 'TorchElastic',
        'distributed (rpc)': 'Distributed RPC',
        'DeviceMesh': 'DeviceMesh',
        'Uncategorized': 'Uncategorized',
        'benchmark': 'Benchmark',
        'aotdispatcher': 'AOTDispatcher',
        'aot autograd': 'AOTAutograd',
        'dataloader_frontend': 'Dataloader Frontend',
        'jit': 'JIT',
        'linalg_frontend': 'Linear Algebra Frontend',
        'inductor (aoti)': 'Ahead-Of-Time Inductor (AOTI)',
        'cuda': 'CUDA',
        'cudnn': 'cuDNN',
        'cpu (x86)': 'CPU (x86)',
        'cpu (aarch64)': 'CPU (AArch64)',
        'xpu': 'XPU',
        'export': 'Export',
        'quantization': 'Quantization',
        'releng': 'Release Engineering',
        'rocm': 'ROCm',
        'build_frontend': 'Build Frontend',
        'inductor': 'Inductor',
        'composability': 'Composability',
        'distributed': 'Distributed',
        'profiler': 'Profiler',
        'dynamo': 'Dynamo',
        'torch.func': 'torch.func',
        'nested tensor_frontend': 'Nested Tensor (NJT)',
        'devx': 'Developer Experience',
        'indexing': 'Indexing',
        'accelerator': 'Accelerator',
        'context parallel': 'Context Parallel',
    }

    # General order in which modules are written within each section. Modules
    # not listed here are appended, sorted alphabetically, after these.
    module_order = [
        'jit',
        'python_frontend',
        'dataloader_frontend',
        'nn_frontend',
        'optim',
        'optimizer_frontend',
        'autograd_frontend',
        # distributed family, keeping their internal ordering
        'distributed',
        'distributed (c10d)',
        'distributed (checkpoint)',
        'distributed (dtensor)',
        'distributed (ddp)',
        'distributed (fsdp)',
        'distributed (fsdp2)',
        'distributed (sharded)',
        'distributed (symm_mem)',
        'distributed (miscellaneous)',
        'distributed (pipeline)',
        'distributed (torchelastic)',
        'distributed (rpc)',
        'DeviceMesh',
        'Uncategorized',
        'linalg_frontend',
        'indexing',
        'profiler',
        'fx',
        'dynamo',
        'inductor',
        'inductor (aoti)',
        'export',
        'aotdispatcher',
        'aot autograd',
        'composability',
        'quantization',
        'nested tensor_frontend',
        'foreach_frontend',
        'onnx',
        'cpp_frontend',
        'devx',
        'build_frontend',
        'releng',
        'cuda',
        'cudnn',
        'cpu (x86)',
        'cpu (aarch64)',
        'mps',
        'rocm',
        'xpu',
    ]
    module_rank = {name: i for i, name in enumerate(module_order)}

    with open(output_filename, 'w') as f:
        # title + table of contents + highlights placeholder (matches prior releases)
        f.write(f"# PyTorch {version} Release Notes\n\n")
        f.write("- [Highlights](#highlights)\n")
        f.write("- [Backwards Incompatible Changes](#backwards-incompatible-changes)\n")
        f.write("- [Deprecations](#deprecations)\n")
        f.write("- [New Features](#new-features)\n")
        f.write("- [Improvements](#improvements)\n")
        f.write("- [Bug fixes](#bug-fixes)\n")
        f.write("- [Performance](#performance)\n")
        f.write("- [Security](#security)\n")
        f.write("- [Developers](#developers)\n\n")
        f.write("# Highlights\n\n")
        f.write(f"{highlights}\n\n")
        f.write("For more details about these highlighted features, you can look "
                "at the release blogpost. Below are the full release notes for this "
                "release. Backwards incompatible changes, deprecations and new features "
                "link up to three of their pull requests; every pull request in the "
                "release is listed by area in the [release notes worksheets]"
                f"(https://github.com/meta-pytorch/torch-release-notes/tree/main/{version}).\n\n")

        for cat_short_name, cat_nice_name in category_order:
            f.write(f"# {cat_nice_name}\n\n")
            if cat_short_name not in per_category_commits:
                print(f'Found no commits for category {cat_short_name}; skipping')
                continue
            cat_commits = per_category_commits[cat_short_name]
            # order by the maintainer-preferred module order; anything not listed
            # falls to the end, sorted alphabetically
            module_names = sorted(
                cat_commits.keys(),
                key=lambda m: (module_rank.get(m, len(module_rank)), m))
            for module_name in module_names:
                assert module_name in module_name_mapping, f"no nice name for {module_name} found; mapping needs to be updated"
                nice_module_name = module_name_mapping[module_name]
                f.write(f"## {nice_module_name}\n\n")
                render = render_heading_commit if cat_short_name in ("bc breaking", "deprecation") else render_commit
                max_links = MAX_PR_LINKS.get(cat_short_name, 0)
                rendered = [render(cap_pr_links(c, max_links)) for c in cat_commits[module_name]]
                # if any entry spans multiple lines, render a "loose" list with a
                # blank line between every item so markdown stays well-formed
                loose = any("\n" in r for r in rendered)
                f.write(("\n\n" if loose else "\n").join(rendered))
                f.write("\n\n")

        # Module blocks are separated by a blank line, but the completed file
        # should end with one newline rather than an additional blank line.
        f.seek(f.tell() - 1)
        f.truncate()


def main(args):
    per_module_commits = {}
    module_source = {}
    for worksheet_dir in args.dir:
        for md_filename in sorted(glob.glob(os.path.join(worksheet_dir, "result_*.md"))):
            with open(md_filename, 'r') as f:
                md_text = f.read()
            module_name, commit_info = parse_result_md(md_text)
            # an area must live in exactly one directory (todo/ and done/ are
            # disjoint), otherwise one copy would silently replace the other
            assert module_name not in per_module_commits, (
                f"area {module_name} appears in both {module_source[module_name]} and {md_filename}")
            per_module_commits[module_name] = commit_info
            module_source[module_name] = md_filename
    per_category_commits = sort_commits_by_category(per_module_commits)
    version_dir = os.path.dirname(os.path.normpath(args.dir[0]))
    # infer the version (e.g. "2.13.0") from the parent dir of the worksheets,
    # unless overridden explicitly
    version = args.version
    if version is None:
        version = os.path.basename(version_dir) or "X.x.x"
    # highlights live in <version dir>/highlights.md so regenerating keeps them
    highlights_path = os.path.join(version_dir, "highlights.md")
    highlights = "TODO"
    if os.path.exists(highlights_path):
        with open(highlights_path, 'r') as f:
            highlights = f.read().strip()
    write_output(per_category_commits, args.output, version, highlights)
    with open(args.output) as f:
        published = publish_text(f.read())
    if args.publish:
        with open(args.output, 'w') as f:
            f.write(published)
    errors = publish_limit_errors(published)
    if errors:
        print(f"error: {'; '.join(errors)}.", file=sys.stderr)
        print(f"{args.output} was written but can't be published. Work with your agent to reduce the size: "
              "tighten and group entries in the worksheets (never in final.md), starting with the largest areas, "
              "then regenerate. Largest areas in the release body:", file=sys.stderr)
        for area, n in sorted(area_sizes(published).items(), key=lambda kv: -kv[1])[:8]:
            print(f"  {area}: {n:,} characters", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    parser = get_arg_parser()
    args = parser.parse_args()
    main(args)
