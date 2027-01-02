import sys
from huggingface_hub import snapshot_download as s
s("Wan-AI/Wan2.1-I2V-14B-480P-Diffusers",allow_patterns=["vae/*"],local_dir="wan21")
for p in ["high_noise_scaled_fp8_e4m3_lightx2v_4step_1030_split","low_noise_scaled_fp8_e4m3_lightx2v_4step_split"][int(sys.argv[1]):int(sys.argv[1])+1]:
  s("lightx2v/Wan2.2-Distill-Models",allow_patterns=["wan2.2_i2v_A14b_"+p+"/*"],local_dir="mod",max_workers=4)
