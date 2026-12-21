import { uploadLimits } from '@/lib/config'

export type FileCheck = { ok: true } | { ok: false; message: string }

function formatMegabytes(bytes: number) {
  return (bytes / (1024 * 1024)).toFixed(1)
}

export function formatFileSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`
  return `${formatMegabytes(bytes)} MB`
}

/** Synchronous checks: type, extension and size. */
export function validateImageFile(file: File): FileCheck {
  const extension = file.name.split('.').pop()?.toLowerCase() ?? ''
  const typeOk = (uploadLimits.mimeTypes as readonly string[]).includes(file.type)
  const extOk = (uploadLimits.extensions as readonly string[]).includes(extension)

  if (!typeOk || !extOk) {
    return {
      ok: false,
      message: 'That file isn’t a PNG, JPG or JPEG image. Choose a different file.',
    }
  }
  if (file.size === 0) {
    return { ok: false, message: 'That file is empty. Choose a different image.' }
  }
  if (file.size > uploadLimits.maxBytes) {
    return {
      ok: false,
      message: `“${file.name}” is ${formatMegabytes(file.size)} MB. The limit is ${uploadLimits.maxMegabytes} MB — try a compressed copy.`,
    }
  }
  return { ok: true }
}

export interface DecodedImage {
  url: string
  width: number
  height: number
}

/** Confirms the browser can actually decode the file, and returns a preview URL. */
export function decodeImage(file: File): Promise<DecodedImage> {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file)
    const img = new Image()
    img.onload = () => {
      if (img.naturalWidth * img.naturalHeight > 24_000_000 || img.naturalWidth > 8192 || img.naturalHeight > 8192) {
        URL.revokeObjectURL(url)
        reject(new Error('image dimensions too large'))
        return
      }
      resolve({ url, width: img.naturalWidth, height: img.naturalHeight })
    }
    img.onerror = () => {
      URL.revokeObjectURL(url)
      reject(new Error('unreadable'))
    }
    img.src = url
  })
}

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/

export function validateEmail(value: string): string | null {
  if (!value.trim()) return 'Enter your email address.'
  if (!EMAIL_PATTERN.test(value.trim())) return 'Enter an email address like name@example.com.'
  return null
}

export function validatePassword(value: string, minLength = 8): string | null {
  if (!value) return 'Enter your password.'
  if (value.length < minLength) return `Use at least ${minLength} characters.`
  return null
}
