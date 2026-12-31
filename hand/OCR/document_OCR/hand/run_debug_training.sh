#!/bin/bash
# Debug training script with CUDA error detection enabled

echo "========================================="
echo "HAND Training - Debug Mode"
echo "========================================="

# Set CUDA debugging flags
export CUDA_LAUNCH_BLOCKING=1
export TORCH_USE_CUDA_DSA=1

# Set GPU devices
export CUDA_VISIBLE_DEVICES=2,3

echo "CUDA_LAUNCH_BLOCKING=1 (synchronous CUDA calls)"
echo "TORCH_USE_CUDA_DSA=1 (device-side assertions enabled)"
echo "Using GPUs: 2,3"
echo ""

# Run training with enhanced error reporting
python train_hand_multigpu.py 2>&1 | tee debug_training_$(date +%Y%m%d_%H%M%S).log

echo ""
echo "========================================="
echo "Training ended"
echo "========================================="
