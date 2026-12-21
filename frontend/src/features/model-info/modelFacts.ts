export interface ModelFact {
  label: string
  /** null renders as "Not available" — unknown values are never invented. */
  value: string | null
}

export const modelFacts: ModelFact[] = [
  { label: 'Task', value: 'Binary image classification' },
  { label: 'Classes', value: 'Normal · Pneumonia' },
  { label: 'Model family', value: 'Convolutional neural network (CNN)' },
  { label: 'Framework', value: 'PyTorch' },
  { label: 'Explainability', value: 'Grad-CAM' },
  { label: 'Serving', value: 'FastAPI' },
  { label: 'Project backbone', value: 'DenseNet121 (project design; service not verified)' },
  { label: 'Project input resolution', value: '224 × 224 pixels (training design)' },
  { label: 'Project dataset', value: 'Chest X-ray Pneumonia (project dataset)' },
  { label: 'Validation metrics', value: null },
  { label: 'Model version', value: null },
  { label: 'Training date', value: null },
]
