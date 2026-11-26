import React, { Suspense, lazy, useCallback, useEffect, useRef, useState } from 'react';
import { Upload, FileText, Database, Info, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';
import { SectionHeader, EmptyState } from '@/components/ui';
import { api } from '@/services/api';
import type { APIResponse, ProcessedDataset } from '@/types';

const MLIntelligencePanel = lazy(() =>
  import('@/components/MLIntelligencePanel').then(module => ({
    default: module.MLIntelligencePanel,
  })),
);

type UploadState = 'idle' | 'hovering' | 'selected';
type UploadPhase = 'uploading' | 'processing' | 'complete' | null;
const MAX_FILE_SIZE_BYTES = 750 * 1024 * 1024;
const MAX_TOTAL_SIZE_BYTES = 800 * 1024 * 1024;
const MAX_FILES = 3;

const SUPPORTED_DATASETS = [
  {
    name: 'Elliptic++',
    files: 'txs_features.csv · txs_classes.csv · txs_edgelist.csv',
    status: 'Primary',
    statusColor: '#397B68',
    statusBg: 'rgba(57,123,104,0.1)',
  },
  {
    name: 'IBM AMLSim',
    files: 'transactions.csv (synthetic banking)',
    status: 'Planned',
    statusColor: '#68756F',
    statusBg: 'rgba(104,117,111,0.1)',
  },
  {
    name: 'Custom CSV',
    files: 'User-provided transaction data',
    status: 'Supported',
    statusColor: '#397B68',
    statusBg: 'rgba(57,123,104,0.1)',
  },
];

const CONFIG_ROWS = [
  { label: 'Feature Engineering', value: 'Auto-detect' },
  { label: 'Label Column',         value: 'Auto-detect' },
  { label: 'Graph Construction',   value: 'From edgelist' },
];

function validateSelectedFiles(files: File[]): string | null {
  const unsupported = files.find(file => !file.name.toLowerCase().endsWith('.csv'));
  if (unsupported) {
    return `${unsupported.name} is not a CSV file. No selected files were uploaded.`;
  }
  if (files.length > MAX_FILES) {
    return `A maximum of ${MAX_FILES} CSV files is allowed.`;
  }
  const oversized = files.find(file => file.size > MAX_FILE_SIZE_BYTES);
  if (oversized) {
    return `${oversized.name} exceeds the 750 MB individual file limit.`;
  }
  const totalSize = files.reduce((total, file) => total + file.size, 0);
  if (totalSize > MAX_TOTAL_SIZE_BYTES) {
    return 'The combined upload exceeds the 800 MB total size limit.';
  }
  return null;
}

export const TransactionAnalysis: React.FC = () => {
  const [uploadState, setUploadState] = useState<UploadState>('idle');
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [dataset, setDataset] = useState<ProcessedDataset | null>(null);
  const [progress, setProgress] = useState(0);
  const [uploading, setUploading] = useState(false);
  const [uploadPhase, setUploadPhase] = useState<UploadPhase>(null);
  const [datasetLoading, setDatasetLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const uploadController = useRef<AbortController | null>(null);

  useEffect(() => {
    let active = true;
    api.analysis.getDataset().then((response) => {
      const result = response as APIResponse<ProcessedDataset>;
      if (active && result.data) setDataset(result.data);
    }).catch((err: unknown) => {
      if (active) setError(err instanceof Error ? err.message : 'Could not load the saved dataset status.');
    }).finally(() => {
      if (active) setDatasetLoading(false);
    });
    return () => { active = false; };
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    const files = Array.from(e.dataTransfer.files);
    if (files.length) {
      const validationError = validateSelectedFiles(files);
      if (validationError) {
        setSelectedFiles([]);
        setUploadState('idle');
        setError(validationError);
      } else {
        setSelectedFiles(files.slice(0, MAX_FILES));
        setUploadState('selected');
        setError(null);
      }
    } else {
      setUploadState('idle');
      setError('Please select CSV files only.');
    }
  }, []);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files ?? []);
    if (files.length) {
      const validationError = validateSelectedFiles(files);
      if (validationError) {
        setSelectedFiles([]);
        setUploadState('idle');
        setError(validationError);
      } else {
        setSelectedFiles(files.slice(0, MAX_FILES));
        setUploadState('selected');
        setError(null);
      }
    } else {
      setSelectedFiles([]);
      setUploadState('idle');
    }
    e.currentTarget.value = '';
  };

  const handleUpload = async () => {
    if (!selectedFiles.length) return;
    const validationError = validateSelectedFiles(selectedFiles);
    if (validationError) {
      setError(validationError);
      return;
    }
    setUploading(true);
    setProgress(0);
    setUploadPhase('uploading');
    setError(null);
    const controller = new AbortController();
    uploadController.current = controller;
    try {
      const response = await api.analysis.uploadDataset(
        selectedFiles,
        setProgress,
        setUploadPhase,
        controller.signal,
      ) as APIResponse<ProcessedDataset>;
      if (response.data) {
        setDataset(response.data);
        window.dispatchEvent(new Event('nyxtrace:dataset-updated'));
      }
      setUploadState('selected');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Dataset upload failed.');
      setUploadPhase(null);
    } finally {
      uploadController.current = null;
      setUploading(false);
    }
  };

  const dropBorder = uploadState === 'hovering' ? '#397B68' : uploadState === 'selected' ? 'rgba(57,123,104,0.5)' : '#E4EBE7';
  const dropBg    = uploadState === 'hovering' ? 'rgba(57,123,104,0.05)' : uploadState === 'selected' ? 'rgba(57,123,104,0.05)' : '#F8FAF9';

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Transaction Analysis"
        subtitle="Dataset upload and preprocessing workspace"
      />

      {/* Dataset processing notice */}
      <div className="card p-4" style={{ borderLeft: '2px solid #A87A22' }}>
        <div className="flex items-start gap-3">
          <Info className="w-4 h-4 text-warn mt-0.5 flex-shrink-0" />
          <div>
            <p className="text-sm font-medium text-warn">Dataset processing</p>
            <p className="text-xs text-muted mt-1">
              Upload and preprocess Elliptic++ CSV files below. Supervised models are trained on licit and
              illicit labels; unknown labels are never treated as licit.
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload + info panel */}
        <div className="lg:col-span-2 space-y-4">
          <div className="card p-5">
            <p className="section-label mb-4">Dataset Upload</p>
            <div
              onDragOver={e => { e.preventDefault(); setUploadState('hovering'); }}
              onDragLeave={() => { if (uploadState !== 'selected') setUploadState('idle'); }}
              onDrop={handleDrop}
              className="relative rounded-xl p-10 text-center transition-all duration-150"
              style={{ border: `2px dashed ${dropBorder}`, backgroundColor: dropBg }}
            >
              {uploadState === 'selected' && selectedFiles.length ? (
                <div className="space-y-3">
                  <CheckCircle2 className="w-10 h-10 text-brand mx-auto" />
                  <div className="space-y-1">
                    {selectedFiles.map(file => (
                      <div key={file.name}>
                        <p className="text-sm font-medium text-ink">{file.name}</p>
                        <p className="text-xs text-muted">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                      </div>
                    ))}
                  </div>
                  {uploading ? (
                    <div className="max-w-xs mx-auto">
                      <div className="h-1.5 rounded-full bg-mist overflow-hidden">
                        <div className="h-full bg-brand transition-all" style={{ width: `${progress}%` }} />
                      </div>
                      <p className="text-xs text-brand mt-2 flex items-center justify-center gap-1.5">
                        <Loader2 className="w-3 h-3 animate-spin" />
                        {uploadPhase === 'processing'
                          ? 'Upload complete · validating and processing on server'
                          : `Uploading request data ${progress}%`}
                      </p>
                      <button
                        type="button"
                        onClick={() => uploadController.current?.abort()}
                        className="text-xs text-danger hover:text-danger underline mt-2"
                      >
                        Cancel upload
                      </button>
                    </div>
                  ) : (
                    <button onClick={handleUpload} className="btn-primary mx-auto">
                      <Upload className="w-4 h-4" />
                      Upload &amp; Process
                    </button>
                  )}
                  <button
                    onClick={() => { setSelectedFiles([]); setUploadState('idle'); setProgress(0); setUploadPhase(null); setError(null); }}
                    className="text-xs text-muted hover:text-body underline"
                    disabled={uploading}
                  >
                    Remove files
                  </button>
                </div>
              ) : (
                <div className="space-y-3">
                  <Upload className="w-10 h-10 mx-auto text-muted" />
                  <div>
                    <p className="text-sm font-medium text-body">Drop your CSV file here</p>
                    <p className="text-xs text-muted mt-1">or</p>
                  </div>
                  <label className="btn-primary cursor-pointer">
                    <FileText className="w-4 h-4" />
                    Browse File
                    <input type="file" accept=".csv" multiple onChange={handleFileChange} className="hidden" />
                  </label>
                  <p className="text-xs text-muted">Accepted: CSV · 750 MB per file · 800 MB total</p>
                </div>
              )}
            </div>
            {error && (
              <div className="mt-4 flex items-start gap-2 rounded-lg p-3" style={{ backgroundColor: 'rgba(169,75,68,0.08)', border: '1px solid rgba(169,75,68,0.25)' }}>
                <AlertCircle className="w-4 h-4 text-danger mt-0.5 flex-shrink-0" />
                <p className="text-xs text-danger">{error}</p>
              </div>
            )}
          </div>

          {/* Dataset information */}
          <div className="card p-5">
            <p className="section-label mb-4">Dataset Information</p>
            {!dataset ? (
              <EmptyState
                icon={<Database className="w-6 h-6" />}
                title={datasetLoading ? 'Loading Dataset Status' : 'No Dataset Loaded'}
                description={datasetLoading ? 'Checking for a previously uploaded dataset.' : 'Upload CSV files to view row count, column names, data types, and missing-value statistics.'}
              />
            ) : (
              <div className="space-y-4">
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {[
                    ['Transactions', dataset.total_transactions],
                    ['Edges', dataset.total_edges],
                    ['Missing Values', dataset.missing_values],
                    ['Duplicate Rows', dataset.duplicate_rows],
                  ].map(([label, value]) => (
                    <div key={String(label)} className="rounded-lg p-3" style={{ backgroundColor: '#F0F4F2' }}>
                      <p className="text-[0.65rem] uppercase tracking-wider text-muted">{label}</p>
                      <p className="text-lg font-semibold text-ink mt-1">{Number(value).toLocaleString()}</p>
                    </div>
                  ))}
                </div>
                {dataset.files.map(file => (
                  <div key={file.filename} className="rounded-lg overflow-hidden" style={{ border: '1px solid #E4EBE7' }}>
                    <div className="flex items-center justify-between p-3" style={{ backgroundColor: '#FFFFFF' }}>
                      <div>
                        <p className="text-sm text-ink">{file.filename}</p>
                        <p className="text-xs text-muted mt-0.5">{file.role} · {file.processed_rows.toLocaleString()} rows · {file.total_columns} columns</p>
                      </div>
                      <span className="text-xs text-brand flex items-center gap-1"><CheckCircle2 className="w-3 h-3" /> Valid</span>
                    </div>
                    <div className="overflow-x-auto">
                      <table className="data-table">
                        <thead>
                          <tr className="text-muted" style={{ borderBottom: '1px solid #E4EBE7' }}>
                            <th className="text-left p-2.5">Column</th>
                            <th className="text-left p-2.5">Type</th>
                            <th className="text-right p-2.5">Missing</th>
                            <th className="text-right p-2.5">Unique</th>
                          </tr>
                        </thead>
                        <tbody>
                          {file.column_info.map(column => (
                            <tr key={column.name} style={{ borderBottom: '1px solid #E4EBE7' }}>
                              <td className="p-2.5 text-body font-mono">{column.name}</td>
                              <td className="p-2.5 text-muted">{column.dtype}</td>
                              <td className="p-2.5 text-right text-muted">{column.missing}</td>
                              <td className="p-2.5 text-right text-muted">{column.unique}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Transaction summary and validation */}
          <div className="card p-5">
            <p className="section-label mb-4">Transaction Summary</p>
            {!dataset ? (
              <EmptyState
                icon={<FileText className="w-6 h-6" />}
                title="No Summary Available"
                description="A statistical summary of transactions will appear here after processing."
              />
            ) : (
              <div className="space-y-4">
                <div className="grid grid-cols-3 gap-3">
                  {(['licit', 'illicit', 'unknown'] as const).map(label => (
                    <div key={label} className="rounded-lg p-3" style={{ backgroundColor: '#F0F4F2' }}>
                      <p className="text-xs capitalize text-muted">{label}</p>
                      <p className="text-base font-semibold text-ink mt-1">{dataset.label_counts[label]?.toLocaleString() ?? 0}</p>
                    </div>
                  ))}
                </div>
                {dataset.files.map(file => (
                  <div key={file.filename}>
                    <p className="text-xs font-medium text-body mb-2">{file.filename} preview</p>
                    {file.preview.length ? (
                      <div className="overflow-x-auto rounded-lg" style={{ border: '1px solid #E4EBE7' }}>
                        <table className="data-table">
                          <thead>
                            <tr>
                              {file.columns.slice(0, 8).map(column => (
                                <th key={column} className="text-left p-2.5 text-muted whitespace-nowrap">{column}</th>
                              ))}
                            </tr>
                          </thead>
                          <tbody>
                            {file.preview.slice(0, 5).map((row, index) => (
                              <tr key={index} style={{ borderBottom: '1px solid #E4EBE7' }}>
                                {file.columns.slice(0, 8).map(column => (
                                  <td key={column} className="p-2.5 text-muted whitespace-nowrap">
                                    {row[column] === null || row[column] === undefined ? '—' : String(row[column]).slice(0, 24)}
                                  </td>
                                ))}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    ) : (
                      <p className="text-xs text-muted">No preview rows available.</p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          {/* Config */}
          <div className="card p-5">
            <p className="section-label mb-3">Analysis Configuration</p>
            <div className="space-y-0">
              {CONFIG_ROWS.map(({ label, value }) => (
                <div
                  key={label}
                  className="flex items-center justify-between py-2.5"
                  style={{ borderBottom: '1px solid #E4EBE7' }}
                >
                  <span className="text-xs text-muted">{label}</span>
                  <span className="text-xs text-muted font-mono">{value}</span>
                </div>
              ))}
            </div>
            <div className="pt-4">
              <div className="rounded-lg p-3 text-center" style={{ backgroundColor: '#F0F4F2' }}>
                <p className="text-xs text-muted">Validation &amp; preprocessing</p>
                <p className="text-xs text-brand mt-1">{dataset ? 'Complete' : 'Ready'}</p>
              </div>

            </div>
          </div>

          {/* Supported datasets */}
          <div className="card p-5">
            <p className="section-label mb-3">Supported Datasets</p>
            <div className="space-y-3">
              {SUPPORTED_DATASETS.map(ds => (
                <div
                  key={ds.name}
                  className="p-3 rounded-lg"
                  style={{ backgroundColor: '#F0F4F2' }}
                >
                  <div className="flex items-start justify-between gap-2">
                    <span className="text-xs font-medium text-ink">{ds.name}</span>
                    <span
                      className="font-medium flex-shrink-0"
                      style={{
                        fontSize: '0.6rem',
                        padding: '1px 6px',
                        borderRadius: '3px',
                        backgroundColor: ds.statusBg,
                        color: ds.statusColor,
                      }}
                    >
                      {ds.status}
                    </span>
                  </div>
                  <p className="text-xs text-muted mt-1 leading-relaxed">{ds.files}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Elliptic++ note */}
          <div className="card p-4" style={{ border: '1px solid #E4EBE7' }}>
            <p className="text-xs text-muted leading-relaxed">
              <span className="text-body font-medium">Note:</span> Elliptic++ contains{' '}
              <span className="text-body">cryptocurrency</span> transaction data, not conventional bank
              records. Column schemas are inspected at preprocessing time — no hardcoded assumptions are made.
            </p>
          </div>
        </div>
      </div>
      <Suspense fallback={<div className="card p-6 text-center text-xs text-muted">Loading ML intelligence panel…</div>}>
        <MLIntelligencePanel />
      </Suspense>
    </div>
  );
};
