import { useEffect, useRef, useState } from "react";

export default function WebcamCapture({ onCapture, capturedPreviewUrl, onRetake }) {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (capturedPreviewUrl) {
      stopStream();
      return;
    }

    let cancelled = false;
    setError("");

    navigator.mediaDevices
      ?.getUserMedia({ video: true })
      .then((stream) => {
        if (cancelled) {
          stream.getTracks().forEach((track) => track.stop());
          return;
        }
        streamRef.current = stream;
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      })
      .catch(() => {
        setError("Could not access your camera. Please allow camera permission and retry.");
      });

    return () => {
      cancelled = true;
      stopStream();
    };
  }, [capturedPreviewUrl]);

  const stopStream = () => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
  };

  const handleCapture = () => {
    const video = videoRef.current;
    if (!video || !video.videoWidth) return;
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video, 0, 0);
    canvas.toBlob((blob) => {
      if (blob) onCapture(blob);
    }, "image/jpeg");
  };

  if (capturedPreviewUrl) {
    return (
      <div className="webcam-capture">
        <img className="photo-preview-thumbnail" src={capturedPreviewUrl} alt="Captured" />
        <button type="button" className="secondary-button" onClick={onRetake}>
          Retake photo
        </button>
      </div>
    );
  }

  return (
    <div className="webcam-capture">
      {error ? (
        <p className="field-error">{error}</p>
      ) : (
        <video ref={videoRef} className="webcam-preview" autoPlay playsInline muted />
      )}
      <button
        type="button"
        className="primary-button webcam-capture-button"
        onClick={handleCapture}
        disabled={!!error}
      >
        Capture photo
      </button>
    </div>
  );
}
