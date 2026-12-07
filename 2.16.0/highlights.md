> **AI-generated proposal.** Drafted from this release's New Features and BC-breaking entries and a pre-cut release blog draft; replace it with the release blog's highlights before publishing.

<table>
  <tr><td><strong>Deprecated TorchScript frontend APIs are removed</strong>: <code>torch.jit.script</code>, <code>trace</code>, <code>load</code>, <code>save</code>, <code>freeze</code> and related APIs, and <code>torch.load</code> of TorchScript archives, now raise errors; migrate to <code>torch.export</code> and <code>torch.compile</code></td></tr>
  <tr><td><strong><code>torch.compiler.precompile</code> captures whole programs</strong>: <code>DynamoTracer</code> is the default, so a capture can span graph breaks, shape-dependent branches and multiple calls, and serving can run with no compilation at all</td></tr>
  <tr><td><strong>Public functional collectives</strong> in <code>torch.distributed.functional_collectives</code>, with autograd support and per-collective NCCL configuration; <code>torch.distributed.nn.functional</code> is deprecated</td></tr>
  <tr><td><strong>Encrypted distributed traffic</strong>: TCPStore rendezvous can use TLS (certificates or TLS 1.3 pre-shared keys), and NCCL traffic can be encrypted with a pre-shared key</td></tr>
  <tr><td><strong>Process group backends written in Python</strong> through the new public <code>dist.BackendBase</code>, and one-sided transports gain a Mooncake backend and multi-peer endpoints</td></tr>
  <tr><td><strong>CUDA graphs for AOTInductor models</strong>, checked at compile time and run through <code>run_with_lazy_cuda_graphs</code>, plus AOTInductor, CUDA graph tree and FlexAttention support for out-of-tree accelerators</td></tr>
  <tr><td><strong>Faster Apple Silicon</strong> as attention, LSTM, FFT and normalization move to native Metal kernels (attention 2.07–2.44x faster than MPSGraph)</td></tr>
  <tr><td><strong>Broader platform support</strong>: CUDA 13.5 wheels alongside the default CUDA 13.2, ROCm 10.1 and 10.2 wheels, Windows CUDA wheels that use NVIDIA's PyPI runtime packages, and faster FSDP2 sharding on non-zero dimensions</td></tr>
</table>

<!-- Highlight sources (PRs): TorchScript #203621; precompile #198217 #198138 #198953 #199153 #199154; functional collectives #194826 #199224 #200479 #200480 #200880; TLS #204159 #204260 #204291 #204294; Python backends #200689 #202141 #202176; transports #202535 #202536 #202670 #204113 #204136; AOTI CUDA graphs #202227 #202228 #202229 #202231 #203116; PrivateUse1 #192970 #194598 #200484 #201098 #204396; MPS #201361 #201411 #201745 #201751 #201756 #201765; CUDA 13.5 #204391 #204828 #205032 #205742; ROCm #196753 #201967; Windows CUDA #194056 #202589; FSDP2 #197204 #197701 #200034 #203312 #204750 -->
