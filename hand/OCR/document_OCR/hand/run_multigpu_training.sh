#!/bin/bash
# Multi-GPU Training runner script with logging

# Use GPUs 2 and 3 (most free memory)
export CUDA_VISIBLE_DEVICES=2,3

# Enable synchronous CUDA for better error messages during development
# Comment out for faster training once stable
# export CUDA_LAUNCH_BLOCKING=1

# Create output directory
mkdir -p outputs/hand_curriculum_multigpu/logs

# Log file with timestamp
LOGFILE="outputs/hand_curriculum_multigpu/logs/training_$(date +%Y%m%d_%H%M%S).log"

echo "========================================" | tee -a $LOGFILE
echo "HAND Multi-GPU Training Started: $(date)" | tee -a $LOGFILE
echo "Using GPUs: $CUDA_VISIBLE_DEVICES" | tee -a $LOGFILE
echo "========================================" | tee -a $LOGFILE
echo "" | tee -a $LOGFILE

# Run multi-GPU training with output logged
python train_hand_multigpu.py 2>&1 | tee -a $LOGFILE

echo "" | tee -a $LOGFILE
echo "========================================" | tee -a $LOGFILE
echo "HAND Multi-GPU Training Ended: $(date)" | tee -a $LOGFILE
echo "========================================" | tee -a $LOGFILE
