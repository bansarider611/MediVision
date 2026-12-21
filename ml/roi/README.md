# Anatomical Region of Interest (ROI) Research

## 1. Objective

Investigate whether anatomical ROI preprocessing can reduce irrelevant background information in chest X-rays and potentially improve pneumonia classification and Grad-CAM explanations.

## 2. Motivation

The baseline DenseNet121 model occasionally highlights regions outside the lungs in Grad-CAM visualizations. This motivated an investigation into anatomy-guided preprocessing and potential shortcut learning.

## 3. Methods

### Phase 1: Traditional Computer Vision

- Pixel intensity and histogram analysis.
- Border-connected background detection.
- OpenCV connected component analysis.
- Conservative bounding box extraction.
- Foreground masking.

The conservative OpenCV cropping approach removed an average of 0.141% of the original image area across 20 samples.

### Phase 2: Anatomical Segmentation

A pretrained PSPNet model from TorchXRayVision was used to identify anatomical structures in chest X-rays.

Model specifications:

- Parameters: 68,068,316
- Checkpoint size: 260.34 MiB
- Input shape: [1, 1, 512, 512]
- Output shape: [1, 14, 512, 512]
- Average CPU inference time: 4.371 seconds across six images

The experiment focused on the left lung, right lung, heart and diaphragmatic surface.

### Phase 3: ROI Refinement

Four anatomical cropping configurations were evaluated on the same 20 images, consisting of 10 NORMAL and 10 PNEUMONIA samples.

## 4. Experimental Results

| Configuration | Average Cropped | Fallback Rate |
|---|---:|---:|
| OpenCV | 0.141% | 0% |
| PSPNet V1 | 10.384% | 0% |
| PSPNet V2-10 | 8.143% | 30% |
| PSPNet V2-15 | 3.631% | 20% |
| PSPNet V2-20 | 1.850% | 10% |

A total of 80 anatomical ROI configurations were evaluated.

All final bounding boxes passed the implemented retention checks, including cases where the original image was returned through the fallback mechanism.

V1 achieved the highest average cropping percentage among the tested configurations.

## 5. Safety Mechanisms

- Predicted anatomical mask retention checks.
- Minimum retained image area.
- Minimum lung mask area.
- Original image fallback.
- Bounding box clipping.
- Nonfinite output detection.

These are experimental engineering safeguards, not clinically validated safety mechanisms.

## 6. Limitations

- Small exploratory sample size.
- No ground-truth anatomical segmentation masks.
- Pediatric segmentation accuracy has not been independently validated.
- External markers and objects are not completely removed.
- Additional computational and deployment requirements.
- Potential class-dependent cropping behavior.
- No classifier retraining or comparative classification evaluation performed.
- No demonstrated improvement in Grad-CAM localization.

## 7. Engineering Decision

The original DenseNet121 model remains the primary model for the MediVision MVP.

PSPNet-based preprocessing is retained as an experimental research extension because its classification benefits have not yet been established and its computational requirements are significantly higher.

## 8. Future Work

- Validate segmentation on a larger development subset.
- Improve anatomical ROI quality checks.
- Prepare an ROI-processed dataset.
- Retrain DenseNet121 using consistent data splits.
- Compare classification metrics and Grad-CAM visualizations.
- Evaluate inference latency and deployment feasibility.

## 9. References

- TorchXRayVision: https://github.com/mlmed/torchxrayvision
- Chest X-Ray Images (Pneumonia): https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia

## 10. Disclaimer

This experiment is intended for educational and research purposes only. It is not clinically validated and must not be used for medical diagnosis.