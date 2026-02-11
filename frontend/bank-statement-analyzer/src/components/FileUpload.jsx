import React, { useRef, useState } from "react";
import { Upload, FileText, AlertCircle, Loader2 } from "lucide-react";
import "./FileUpload.css";

export const FileUpload = ({ onUpload, isLoading, error }) => {
  const inputRef = useRef(null);
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      onUpload(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      onUpload(e.target.files[0]);
    }
  };

  const onButtonClick = () => {
    if (inputRef.current) {
      inputRef.current.click();
    }
  };

  return (
    <div className="upload-wrapper">
      <div className="upload-header">
        <h2 className="upload-title">Analyze Your Spending</h2>
        <p className="upload-subtitle">
          Upload your bank statement PDF to get instant financial insights and
          predictions.
        </p>
      </div>

      <div
        className={`drop-zone ${dragActive ? "active" : ""} ${
          isLoading ? "loading" : ""
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={!isLoading ? onButtonClick : undefined}
      >
        <input
          ref={inputRef}
          type="file"
          className="hidden"
          accept=".pdf"
          onChange={handleChange}
          disabled={isLoading}
        />

        {isLoading ? (
          <div className="flex flex-col items-center animate-pulse">
            <Loader2 className="w-12 h-12 text-blue-500 animate-spin mb-4" />
            <p className="text-sm font-medium text-slate-600">
              Analyzing transactions...
            </p>
            <p className="text-xs text-slate-400 mt-1">
              This may take a few seconds
            </p>
          </div>
        ) : (
          <>
            <div className="icon-container">
              <Upload className="upload-icon" />
            </div>
            <p className="upload-text">
              <span className="upload-highlight">Click to upload</span> or drag
              and drop
            </p>
            <p className="upload-hint">PDF Bank Statements only</p>
          </>
        )}
      </div>

      {error && (
        <div className="error-message">
          <AlertCircle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
          <div className="error-text">{error}</div>
        </div>
      )}

      {/*<div className="features-row">
        <div className="feature-item">
          <FileText className="w-4 h-4" />
          <span className="feature-text">Secure Parsing</span>
        </div>
        <div className="feature-item">
          <FileText className="w-4 h-4" />
          <span className="feature-text">AI Analysis</span>
        </div>
      </div>*/}
    </div>
  );
};
