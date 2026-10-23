---
name: polymath-ai
description: Enterprise Local Model Runtime Manager combining Google LiteRT-LM (Mali-G610 GPU) and Native Llama C-ABI with Wake->Execute->Sleep lifecycle.
---

# Polymath-AI Runtime Manager Skill

The `polymath-ai` runtime manager provides hardware-accelerated local AI model execution directly on Android Termux (Dimensity 7200 Pro, Mali-G610 GPU, 11GB RAM).

## Key Capabilities
- **Google LiteRT-LM SDK**: Native GPU acceleration via OpenCL / `libGLESv3.so` for `.litertlm` models.
- **Native Llama C-ABI**: Clang 21 aarch64 native server for `.gguf` models (defaulting to `phi-3-mini-q4.gguf`).
- **Wake -> Execute -> Sleep (WES)**: 60-second idle keepalive timer. Automatically frees VRAM and CPU to 0% footprint when idle.
- **Thermal & Battery Governor**: Watches device temperature via `termux-battery-status`. Throttles threads at 39°C and pauses execution at 41°C.
- **ZeroMQ & FastMCP Bridges**: Integrated into `ComputeRes` Gateway (`local_model_generate`) and `polymath-nodeos` (`Local_Model_Task`).

## CLI Usage
```bash
# Check status, device temp, and memory residency
polymath-ai status

# Run inference with auto-loaded model
polymath-ai run "Explain quantum computing in one sentence."

# Run inference with spatial AST symbol injection from NodeOS
polymath-ai run "How does this engine initialize?" -s "LiteRTEngine"

# Benchmark GPU/CPU generation speed
polymath-ai benchmark -m /sdcard/models/SmolLM2_360M_instruct.litertlm

# Start OpenAI-compatible REST server (port 57160)
polymath-ai serve

# Put engine to sleep (0% CPU footprint)
polymath-ai sleep
```

## Python SDK Integration
```python
from polymath_ai.manager import PolymathAIManager

manager = PolymathAIManager()
output = manager.generate("Summarize the plan", max_tokens=256)
print(output)
```
