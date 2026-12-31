#!/bin/bash
# Training runner script with logging

# Use GPU 3 which has most free memory
export CUDA_VISIBLE_DEVICES=3

# Enable synchronous CUDA for better error messages
export CUDA_LAUNCH_BLOCKING=1

# Create output directory
mkdir -p outputs/hand_curriculum/logs

# Log file with timestamp
LOGFILE="outputs/hand_curriculum/logs/training_$(date +%Y%m%d_%H%M%S).log"

echo "========================================" | tee -a $LOGFILE
echo "HAND Training Started: $(date)" | tee -a $LOGFILE
echo "Using GPU: $CUDA_VISIBLE_DEVICES" | tee -a $LOGFILE
echo "========================================" | tee -a $LOGFILE
echo "" | tee -a $LOGFILE

# Activate conda environment if needed
# source ~/anaconda3/etc/profile.d/conda.sh
# conda activate hand

# Run training with output logged
python train_hand_curriculum.py 2>&1 | tee -a $LOGFILE

echo "" | tee -a $LOGFILE
echo "========================================" | tee -a $LOGFILE
echo "HAND Training Ended: $(date)" | tee -a $LOGFILE
echo "========================================" | tee -a $LOGFILE
