import { ClipboardCheck, Cpu, ScanSearch, Upload, type LucideIcon } from 'lucide-react'

export interface WorkflowStep {
  id: string
  number: string
  title: string
  summary: string
  detail: string
  icon: LucideIcon
}

export const workflowSteps: WorkflowStep[] = [
  {
    id: 'upload',
    number: '01',
    title: 'Upload a chest X-ray',
    summary: 'Choose a PNG, JPG or JPEG up to 5 MB.',
    detail:
      'The browser checks format, size and readability before anything is sent. It cannot confirm that an image is a chest radiograph — the backend must also validate the upload.',
    icon: Upload,
  },
  {
    id: 'inference',
    number: '02',
    title: 'Model inference',
    summary: 'A PyTorch CNN classifies the image when connected.',
    detail:
      'In the intended pipeline, the FastAPI backend preprocesses the image and runs it through the trained network, which scores two classes: Normal and Pneumonia.',
    icon: Cpu,
  },
  {
    id: 'gradcam',
    number: '03',
    title: 'Explore Grad-CAM',
    summary: 'See which regions shaped the prediction.',
    detail:
      'Grad-CAM combines gradient-weighted feature activations into a coarse heatmap. Compare it against the original with a slider, then zoom in to inspect.',
    icon: ScanSearch,
  },
  {
    id: 'review',
    number: '04',
    title: 'Review the result',
    summary: 'Read the class, confidence and limits together.',
    detail:
      'The result page shows exactly what the model returned — nothing more. Treat it as a learning aid, never as a diagnosis.',
    icon: ClipboardCheck,
  },
]

export interface Limitation {
  title: string
  body: string
}

export const limitations: Limitation[] = [
  {
    title: 'Educational and research use only',
    body: 'MediVision is a learning and portfolio project. It is not a medical device and must never inform treatment decisions.',
  },
  {
    title: 'A narrow classification scope',
    body: 'The model separates two classes, Normal and Pneumonia. It has no notion of any other condition, and it will still answer when neither class applies.',
  },
  {
    title: 'Data and generalisation limits',
    body: 'A model reflects the data it was trained on. Different scanners, populations, positioning or image quality can shift its behaviour in ways that are hard to predict.',
  },
  {
    title: 'Confidence is not certainty',
    body: 'A confidence value is the model’s output score. It is not a probability that the patient has, or lacks, a disease.',
  },
  {
    title: 'Grad-CAM is not a diagnosis',
    body: 'The heatmap highlights regions associated with the model’s prediction. It does not show clinical reasoning, and bright areas are not findings.',
  },
  {
    title: 'A “Normal” result proves nothing',
    body: 'A Normal prediction does not establish the absence of disease. Only a qualified clinician can interpret a radiograph.',
  },
]

export interface PipelineNode {
  id: string
  zone: 'client' | 'server'
  title: string
  tech: string
  body: string
}

export const pipeline: PipelineNode[] = [
  {
    id: 'input',
    zone: 'client',
    title: 'Upload & validate',
    tech: 'React · TypeScript',
    body: 'The interface validates file type, size and readability, previews the image, and sends it as multipart form data.',
  },
  {
    id: 'preprocess',
    zone: 'server',
    title: 'Preprocessing',
    tech: 'Python',
    body: 'The image is resized and normalised to what the network expects. Exact parameters come from the training pipeline and are not yet documented here.',
  },
  {
    id: 'cnn',
    zone: 'server',
    title: 'CNN inference',
    tech: 'PyTorch · DenseNet121 project design',
    body: 'The project uses DenseNet121 to turn the preprocessed image into class scores. The deployed checkpoint is not yet verified.',
  },
  {
    id: 'classify',
    zone: 'server',
    title: 'Binary classification',
    tech: 'Normal · Pneumonia',
    body: 'Two classes only. The reported confidence is the model’s output score, not clinical certainty.',
  },
  {
    id: 'gradcam',
    zone: 'server',
    title: 'Grad-CAM',
    tech: 'Gradient-weighted maps',
    body: 'Gradients of the predicted class flow back to the last convolutional features to produce a coarse localisation heatmap.',
  },
  {
    id: 'review',
    zone: 'client',
    title: 'Review in the browser',
    tech: 'FastAPI → React',
    body: 'When the service is connected, the returned class, confidence and heatmap are displayed. Nothing is simulated when the backend is offline.',
  },
]
