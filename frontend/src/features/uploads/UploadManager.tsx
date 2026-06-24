import React, { useState, useRef } from 'react';
import { useSnackbar } from 'notistack';
import { APIService } from '../../core/apiService';
import LinearProgress from '@mui/material/LinearProgress';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';

export default function UploadManager() {
  const { enqueueSnackbar } = useSnackbar();

  // LMS Loan Master State
  const loanInputRef = useRef<HTMLInputElement>(null);
  const [loanFile, setLoanFile] = useState<File | null>(null);
  const [loanProgress, setLoanProgress] = useState(0);
  const [loanIsUploading, setLoanIsUploading] = useState(false);
  const [loanStatus, setLoanStatus] = useState<string | null>(null);

  // Bank Statement State
  const bankInputRef = useRef<HTMLInputElement>(null);
  const [bankFile, setBankFile] = useState<File | null>(null);
  const [bankProgress, setBankProgress] = useState(0);
  const [bankIsUploading, setBankIsUploading] = useState(false);
  const [bankStatus, setBankStatus] = useState<string | null>(null);

  const handleLoanUpload = async () => {
    if (!loanFile) return;
    setLoanIsUploading(true);
    setLoanProgress(0);
    setLoanStatus('UPLOADING');
    
    try {
      const res = await APIService.uploadFile(loanFile, 'LOAN_MASTER', (evt) => {
        setLoanProgress(Math.round((100 * evt.loaded) / (evt.total || 1)));
      });
      
      const data = res.data;
      if (data.upload_status === 'COMPLETED') {
        setLoanStatus('COMPLETED');
        enqueueSnackbar('LMS Loan Master uploaded and processed successfully!', { variant: 'success' });
        setLoanFile(null);
      } else {
        setLoanStatus('FAILED');
        const fatalErr = data.validation_report?.fatal_error || 'Ingestion failed during validation.';
        enqueueSnackbar(`LMS Ingestion failed: ${fatalErr}`, { variant: 'error' });
      }
    } catch (error: any) {
      console.error(error);
      const apiError = error.response?.data?.error || 'Upload failed due to connection error.';
      enqueueSnackbar(apiError, { variant: 'error' });
      setLoanStatus('FAILED');
    } finally {
      setLoanIsUploading(false);
    }
  };

  const handleBankUpload = async () => {
    if (!bankFile) return;
    setBankIsUploading(true);
    setBankProgress(0);
    setBankStatus('UPLOADING');
    
    try {
      const res = await APIService.uploadFile(bankFile, 'BANK_STATEMENT', (evt) => {
        setBankProgress(Math.round((100 * evt.loaded) / (evt.total || 1)));
      });
      
      const data = res.data;
      if (data.upload_status === 'COMPLETED') {
        setBankStatus('COMPLETED');
        enqueueSnackbar('Bank Statement uploaded and processed successfully!', { variant: 'success' });
        setBankFile(null);
      } else {
        setBankStatus('FAILED');
        const fatalErr = data.validation_report?.fatal_error || 'Ingestion failed during validation.';
        enqueueSnackbar(`Bank Ingestion failed: ${fatalErr}`, { variant: 'error' });
      }
    } catch (error: any) {
      console.error(error);
      const apiError = error.response?.data?.error || 'Upload failed due to connection error.';
      enqueueSnackbar(apiError, { variant: 'error' });
      setBankStatus('FAILED');
    } finally {
      setBankIsUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold dark:text-white">Dual-Stream Ingestion Hub</h1>
        <p className="text-gray-500 dark:text-gray-400 mt-1">Upload both the LMS Loan Master and the Bank Statement files separately in the dedicated sections below.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* LMS Loan Master Card */}
        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-lg border border-gray-100 dark:border-gray-700 flex flex-col justify-between">
          <div>
            <h2 className="text-xl font-bold text-primary dark:text-blue-400 flex items-center gap-2 mb-2">
              <CloudUploadIcon /> LMS Loan Master Ingestion
            </h2>
            <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">Ingest active loan master data including borrower details, loan account numbers, and EMI due amounts.</p>
            
            <div 
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
                  setLoanFile(e.dataTransfer.files[0]);
                }
              }}
              onClick={() => loanInputRef.current?.click()}
              className="border-2 border-dashed border-blue-200 dark:border-blue-900 rounded-xl p-8 text-center cursor-pointer hover:bg-blue-50/30 dark:hover:bg-gray-700/30 transition-all duration-200"
            >
              <input type="file" ref={loanInputRef} className="hidden" onChange={(e) => e.target.files && setLoanFile(e.target.files[0])} accept=".csv,.xlsx,.xls" />
              <p className="text-gray-500 dark:text-gray-400 text-sm">
                {loanFile ? <span className="text-blue-600 dark:text-blue-400 font-bold">{loanFile.name}</span> : "Drag & Drop Loan CSV file here, or click to browse"}
              </p>
            </div>
          </div>

          <div className="mt-6 space-y-4">
            {loanFile && (
              <button onClick={handleLoanUpload} disabled={loanIsUploading} className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 rounded-md font-semibold transition-colors disabled:opacity-50">
                {loanIsUploading ? 'Ingesting LMS...' : 'Upload Loan Master'}
              </button>
            )}

            {(loanIsUploading || loanStatus) && (
              <div className="space-y-2">
                <div className="flex justify-between text-xs font-semibold">
                  <span className="dark:text-gray-300">Status: <span className="text-blue-600 dark:text-blue-400">{loanStatus}</span></span>
                  <span className="dark:text-gray-300">{loanProgress}%</span>
                </div>
                <LinearProgress variant="determinate" value={loanProgress} color="primary" />
              </div>
            )}
          </div>
        </div>

        {/* Bank Statement Card */}
        <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-lg border border-gray-100 dark:border-gray-700 flex flex-col justify-between">
          <div>
            <h2 className="text-xl font-bold text-teal-600 dark:text-teal-400 flex items-center gap-2 mb-2">
              <CloudUploadIcon /> Bank Statement Ingestion
            </h2>
            <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">Ingest bank ledger records, UPI/NEFT transaction narratives, transacted values, and matching UTR references.</p>
            
            <div 
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
                  setBankFile(e.dataTransfer.files[0]);
                }
              }}
              onClick={() => bankInputRef.current?.click()}
              className="border-2 border-dashed border-teal-200 dark:border-teal-900 rounded-xl p-8 text-center cursor-pointer hover:bg-teal-50/30 dark:hover:bg-gray-700/30 transition-all duration-200"
            >
              <input type="file" ref={bankInputRef} className="hidden" onChange={(e) => e.target.files && setBankFile(e.target.files[0])} accept=".csv,.xlsx,.xls" />
              <p className="text-gray-500 dark:text-gray-400 text-sm">
                {bankFile ? <span className="text-teal-600 dark:text-teal-400 font-bold">{bankFile.name}</span> : "Drag & Drop Bank CSV file here, or click to browse"}
              </p>
            </div>
          </div>

          <div className="mt-6 space-y-4">
            {bankFile && (
              <button onClick={handleBankUpload} disabled={bankIsUploading} className="w-full bg-teal-600 hover:bg-teal-700 text-white py-2 rounded-md font-semibold transition-colors disabled:opacity-50">
                {bankIsUploading ? 'Ingesting Bank...' : 'Upload Bank Statement'}
              </button>
            )}

            {(bankIsUploading || bankStatus) && (
              <div className="space-y-2">
                <div className="flex justify-between text-xs font-semibold">
                  <span className="dark:text-gray-300">Status: <span className="text-teal-600 dark:text-teal-400">{bankStatus}</span></span>
                  <span className="dark:text-gray-300">{bankProgress}%</span>
                </div>
                <LinearProgress variant="determinate" value={bankProgress} color="success" />
              </div>
            )}
          </div>
        </div>
      </div>

      {/* AI Comparison & Analysis Portal */}
      <div className="bg-gradient-to-r from-blue-500/10 via-indigo-500/10 to-teal-500/10 dark:from-blue-950/20 dark:via-indigo-950/20 dark:to-teal-950/20 p-6 rounded-2xl border border-blue-100 dark:border-blue-900/40 shadow-lg mt-8 flex flex-col md:flex-row justify-between items-center gap-6">
        <div className="space-y-2">
          <h2 className="text-2xl font-bold dark:text-white flex items-center gap-2">
            ✨ AI Reconciliation & Anomaly Engine
          </h2>
          <p className="text-sm text-gray-600 dark:text-gray-300">
            Compare active LMS Loan Master schedules against Bank statement settlements. Instantly trace UPI/UTR matchings, identify exceptions, and log fraud outlier signals.
          </p>
        </div>
        <div className="flex gap-3 w-full md:w-auto">
          <button 
            onClick={() => window.location.href = '/reconciliation'}
            className="flex-1 md:flex-none bg-indigo-600 hover:bg-indigo-700 text-white font-bold px-6 py-3 rounded-xl transition-all shadow-md shadow-indigo-500/20 hover:shadow-indigo-600/30 flex items-center justify-center gap-2 whitespace-nowrap"
          >
            🚀 Analyze Matches (Grid)
          </button>
          <button 
            onClick={() => window.location.href = '/fraud'}
            className="flex-1 md:flex-none bg-red-600 hover:bg-red-700 text-white font-bold px-6 py-3 rounded-xl transition-all shadow-md shadow-red-500/20 hover:shadow-red-600/30 flex items-center justify-center gap-2 whitespace-nowrap"
          >
            🚨 Analyze Outliers (Fraud)
          </button>
        </div>
      </div>
    </div>
  );
}
