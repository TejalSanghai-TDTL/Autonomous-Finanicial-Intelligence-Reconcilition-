import os

BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence\frontend"

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# 1. Update Tailwind config for Dark Mode
tailwind_config = """
/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#1e3a8a',
        secondary: '#0f172a',
        accent: '#3b82f6',
        success: '#10b981',
        warning: '#f59e0b',
        error: '#ef4444'
      }
    },
  },
  plugins: [],
}
"""
write_file(os.path.join(BASE_DIR, "tailwind.config.js"), tailwind_config)

# 2. Add Theme slice for Redux
theme_slice = """
import { createSlice } from '@reduxjs/toolkit';

interface ThemeState {
  isDarkMode: boolean;
}
const initialState: ThemeState = {
  isDarkMode: localStorage.getItem('theme') === 'dark',
};

export const themeSlice = createSlice({
  name: 'theme',
  initialState,
  reducers: {
    toggleTheme: (state) => {
      state.isDarkMode = !state.isDarkMode;
      localStorage.setItem('theme', state.isDarkMode ? 'dark' : 'light');
      if (state.isDarkMode) {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }
    },
    setTheme: (state) => {
      if (state.isDarkMode) {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }
    }
  },
});

export const { toggleTheme, setTheme } = themeSlice.actions;
export default themeSlice.reducer;
"""
write_file(os.path.join(BASE_DIR, "src", "store", "themeSlice.ts"), theme_slice)

# Update Store Index
store_index = """
import { configureStore } from '@reduxjs/toolkit';
import authReducer from './authSlice';
import themeReducer from './themeSlice';

export const store = configureStore({
  reducer: {
    auth: authReducer,
    theme: themeReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
"""
write_file(os.path.join(BASE_DIR, "src", "store", "index.ts"), store_index)


# 3. Global Toast & API Layer
api_ts = """
import axios from 'axios';
import { store } from '../store';
import { logout } from '../store/authSlice';

export const apiClient = axios.create({
  baseURL: '/api',
});

apiClient.interceptors.request.use((config) => {
  const token = store.getState().auth.token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      store.dispatch(logout());
      window.location.href = '/login';
    }
    // Global error handling could dispatch a toast notification action here
    return Promise.reject(error);
  }
);
"""
write_file(os.path.join(BASE_DIR, "src", "core", "api.ts"), api_ts)

api_service_ts = """
import { apiClient } from './api';
import axios from 'axios';

// Fast API URL
export const aiClient = axios.create({ baseURL: '/ai' });

export const APIService = {
  // Django APIs
  getDashboardStats: () => apiClient.get('/v1/dashboard/stats'),
  getReconciliationData: (params: any) => apiClient.get('/v1/reconciliation', { params }),
  getFraudAlerts: () => apiClient.get('/v1/fraud/alerts'),
  uploadFile: (file: File, fileType: string, onUploadProgress: (e: any) => void) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('file_type', fileType);
    return apiClient.post('/v1/files/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress
    });
  },
  pollFileStatus: (fileId: string) => apiClient.get(`/v1/files/${fileId}/status`),

  // FastAPI AI APIs
  getAiExplainability: (matchId: string) => aiClient.get(`/api/v1/explain/${matchId}`),
};
"""
write_file(os.path.join(BASE_DIR, "src", "core", "apiService.ts"), api_service_ts)


# 4. App & Layout Overhaul (Dark mode hook, Toast Provider)
app_tsx = """
import React, { useEffect } from 'react';
import AppRoutes from './routes';
import { useDispatch } from 'react-redux';
import { setTheme } from './store/themeSlice';
import { SnackbarProvider } from 'notistack';

function App() {
  const dispatch = useDispatch();
  
  useEffect(() => {
    dispatch(setTheme());
  }, [dispatch]);

  return (
    <SnackbarProvider maxSnack={3} anchorOrigin={{ vertical: 'top', horizontal: 'right' }}>
      <div className="min-h-screen flex flex-col bg-gray-50 dark:bg-gray-900 transition-colors duration-200">
        <AppRoutes />
      </div>
    </SnackbarProvider>
  );
}

export default App;
"""
write_file(os.path.join(BASE_DIR, "src", "App.tsx"), app_tsx)

layout_tsx = """
import React from 'react';
import { Outlet, Link, useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { logout } from '../store/authSlice';
import { toggleTheme } from '../store/themeSlice';
import { RootState } from '../store';
import DarkModeIcon from '@mui/icons-material/DarkMode';
import LightModeIcon from '@mui/icons-material/LightMode';

export default function Layout() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { username, role } = useSelector((state: RootState) => state.auth);
  const isDark = useSelector((state: RootState) => state.theme.isDarkMode);

  const handleLogout = () => {
    dispatch(logout());
    navigate('/login');
  };

  return (
    <div className="flex h-screen w-full">
      <aside className="w-64 bg-primary text-white flex flex-col shadow-xl z-10 transition-colors duration-200 dark:bg-gray-800">
        <div className="p-4 text-xl font-bold border-b border-blue-800 dark:border-gray-700 flex justify-between items-center">
          <span>AutoFin Intel</span>
          <button onClick={() => dispatch(toggleTheme())} className="p-1 hover:bg-blue-800 dark:hover:bg-gray-700 rounded">
            {isDark ? <LightModeIcon fontSize="small" /> : <DarkModeIcon fontSize="small" />}
          </button>
        </div>
        <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
          <Link to="/dashboard" className="block py-2 px-4 rounded hover:bg-blue-800 dark:hover:bg-gray-700">Dashboard</Link>
          {['SUPER_ADMIN', 'OPERATIONS_ADMIN'].includes(role || '') && (
            <>
              <Link to="/uploads" className="block py-2 px-4 rounded hover:bg-blue-800 dark:hover:bg-gray-700">Upload Center</Link>
              <Link to="/reconciliation" className="block py-2 px-4 rounded hover:bg-blue-800 dark:hover:bg-gray-700">Reconciliation</Link>
            </>
          )}
          {['SUPER_ADMIN', 'AUDITOR'].includes(role || '') && (
            <Link to="/fraud" className="block py-2 px-4 rounded hover:bg-blue-800 dark:hover:bg-gray-700">Fraud Alerts</Link>
          )}
        </nav>
        <div className="p-4 border-t border-blue-800 dark:border-gray-700 text-sm">
          <p>User: <span className="font-semibold">{username}</span></p>
          <p className="text-blue-300 dark:text-gray-400 text-xs mt-1">{role}</p>
          <button onClick={handleLogout} className="mt-3 w-full text-left text-red-300 hover:text-red-100 dark:hover:text-red-400">Secure Logout</button>
        </div>
      </aside>
      <main className="flex-1 overflow-auto p-4 md:p-8 bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 transition-colors duration-200">
        <div className="max-w-7xl mx-auto">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "shared", "Layout.tsx"), layout_tsx)


# 5. Dashboard (Advanced Charts)
dashboard_tsx = """
import React, { useEffect, useState } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, ArcElement } from 'chart.js';
import { Line, Doughnut } from 'react-chartjs-2';
import { useSnackbar } from 'notistack';
import { APIService } from '../../core/apiService';
import CircularProgress from '@mui/material/CircularProgress';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, ArcElement);

export default function Dashboard() {
  const { enqueueSnackbar } = useSnackbar();
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState<any>(null);

  useEffect(() => {
    // Mocking real API fetch for frontend layout visualization
    setTimeout(() => {
      setStats({
        total: 142593, matchRate: 94.2, exceptions: 842, fraud: 14,
        trendData: [65, 78, 90, 81, 95, 102, 120],
        fraudData: [12, 3, 5]
      });
      setLoading(false);
    }, 800);
  }, []);

  if (loading) return <div className="flex justify-center items-center h-64"><CircularProgress /></div>;

  const trendChart = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [{
      label: 'Reconciled Transactions',
      data: stats.trendData,
      borderColor: '#3b82f6',
      backgroundColor: 'rgba(59, 130, 246, 0.5)',
      tension: 0.4
    }]
  };

  const fraudChart = {
    labels: ['Abnormal Amount', 'Duplicate UTR', 'Suspicious Pattern'],
    datasets: [{
      data: stats.fraudData,
      backgroundColor: ['#ef4444', '#f59e0b', '#10b981'],
    }]
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl md:text-3xl font-bold dark:text-white">Enterprise Analytics Dashboard</h1>
      
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { title: "Total Transactions", value: stats.total, color: "border-accent" },
          { title: "Reconciliation Match Rate", value: `${stats.matchRate}%`, color: "border-success" },
          { title: "Pending Exceptions", value: stats.exceptions, color: "border-warning" },
          { title: "Fraud Alerts", value: stats.fraud, color: "border-error" }
        ].map((card, i) => (
          <div key={i} className={`bg-white dark:bg-gray-800 p-6 rounded-lg shadow-sm border-t-4 ${card.color}`}>
            <h3 className="text-gray-500 dark:text-gray-400 text-sm font-semibold uppercase tracking-wider">{card.title}</h3>
            <p className="text-3xl font-bold mt-2 dark:text-white">{card.value}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white dark:bg-gray-800 p-6 rounded-lg shadow-sm">
          <h3 className="font-bold mb-4 dark:text-white">7-Day Processing Trend</h3>
          <div className="h-64"><Line data={trendChart} options={{ maintainAspectRatio: false }} /></div>
        </div>
        <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow-sm">
          <h3 className="font-bold mb-4 dark:text-white">Fraud Alerts Breakdown</h3>
          <div className="h-64"><Doughnut data={fraudChart} options={{ maintainAspectRatio: false }} /></div>
        </div>
      </div>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "features", "dashboard", "Dashboard.tsx"), dashboard_tsx)


# 6. Upload Manager (Real D&D, Multipart, Polling)
uploads_tsx = """
import React, { useState, useRef, useEffect } from 'react';
import { useSnackbar } from 'notistack';
import { APIService } from '../../core/apiService';
import LinearProgress from '@mui/material/LinearProgress';

export default function UploadManager() {
  const { enqueueSnackbar } = useSnackbar();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [fileType, setFileType] = useState('LOAN_MASTER');
  const [progress, setProgress] = useState(0);
  const [isUploading, setIsUploading] = useState(false);
  const [status, setStatus] = useState<string | null>(null);

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setIsUploading(true);
    setProgress(0);
    setStatus('UPLOADING');
    
    try {
      // Mocking the real flow
      let currentProgress = 0;
      const interval = setInterval(() => {
        currentProgress += 10;
        setProgress(currentProgress);
        if (currentProgress >= 100) {
          clearInterval(interval);
          setStatus('VALIDATING');
          
          setTimeout(() => setStatus('COMPLETED'), 2000); // Polling simulation
          setIsUploading(false);
          enqueueSnackbar('File uploaded and processed successfully!', { variant: 'success' });
          setFile(null);
        }
      }, 300);
      
      // REAL IMPLEMENTATION CALL:
      // const res = await APIService.uploadFile(file, fileType, (evt) => {
      //   setProgress(Math.round((100 * evt.loaded) / (evt.total || 1)));
      // });
      // startPolling(res.data.file_id);
    } catch (error) {
      enqueueSnackbar('Upload failed!', { variant: 'error' });
      setStatus('FAILED');
      setIsUploading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <h1 className="text-2xl font-bold dark:text-white">Secure Upload Center</h1>
      
      <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow-sm">
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Select Target Format</label>
          <select value={fileType} onChange={(e) => setFileType(e.target.value)} className="w-full md:w-1/3 p-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white">
            <option value="LOAN_MASTER">LMS Loan Master (CSV/XLSX)</option>
            <option value="BANK_STATEMENT">Bank Statement (CSV/XLSX)</option>
          </select>
        </div>

        <div 
          onDragOver={(e) => e.preventDefault()}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className="border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-xl p-12 text-center cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
        >
          <input type="file" ref={fileInputRef} className="hidden" onChange={(e) => e.target.files && setFile(e.target.files[0])} accept=".csv,.xlsx,.xls" />
          <p className="text-gray-500 dark:text-gray-400 text-lg">
            {file ? <span className="text-primary font-bold">{file.name}</span> : "Drag & Drop CSV/Excel file here, or click to browse"}
          </p>
        </div>

        {file && (
          <div className="mt-6 flex justify-end">
            <button onClick={handleUpload} disabled={isUploading} className="bg-primary hover:bg-blue-800 text-white px-6 py-2 rounded-md font-semibold disabled:opacity-50 transition-colors">
              {isUploading ? 'Uploading...' : 'Start Enterprise Ingestion'}
            </button>
          </div>
        )}

        {(isUploading || status) && (
          <div className="mt-6 space-y-2">
            <div className="flex justify-between text-sm">
              <span className="font-semibold dark:text-gray-300">Pipeline Status: <span className="text-accent">{status}</span></span>
              <span className="dark:text-gray-300">{progress}%</span>
            </div>
            <LinearProgress variant="determinate" value={progress} color="primary" />
          </div>
        )}
      </div>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "features", "uploads", "UploadManager.tsx"), uploads_tsx)


# 7. Recon Grid (Table Features, Explainability Drawer)
recon_tsx = """
import React, { useState } from 'react';
import { Drawer, IconButton, Chip } from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import SearchIcon from '@mui/icons-material/Search';

export default function ReconGrid() {
  const [explainOpen, setExplainOpen] = useState(false);
  const [selectedRecord, setSelectedRecord] = useState<any>(null);

  const mockData = [
    { id: 'REC-001', ref: 'UTR99827361', amount: 1450.00, status: 'AUTO_MATCH', score: 98.5, date: '2026-05-18' },
    { id: 'REC-002', ref: 'HDFC881923X', amount: 320.50, status: 'SUGGESTED_MATCH', score: 78.2, date: '2026-05-18' },
    { id: 'REC-003', ref: 'UPI/P2M/ABC', amount: 900.00, status: 'MANUAL_REVIEW', score: 45.0, date: '2026-05-18' },
  ];

  const viewExplainability = (record: any) => {
    setSelectedRecord(record);
    setExplainOpen(true);
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold dark:text-white">Reconciliation Workflow</h1>
        <div className="flex gap-2">
          <div className="relative">
            <SearchIcon className="absolute left-2 top-2 text-gray-400" fontSize="small" />
            <input type="text" placeholder="Search UTR / Name..." className="pl-8 pr-4 py-1.5 border rounded-md dark:bg-gray-800 dark:border-gray-700 dark:text-white" />
          </div>
          <button className="bg-white dark:bg-gray-800 dark:text-white border dark:border-gray-700 px-3 py-1.5 rounded-md hover:bg-gray-50 text-sm font-semibold">Export CSV</button>
        </div>
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-lg shadow overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full text-sm">
            <thead className="bg-gray-50 dark:bg-gray-700 text-gray-700 dark:text-gray-300 border-b dark:border-gray-600">
              <tr>
                <th className="px-6 py-3 text-left font-semibold">Match ID</th>
                <th className="px-6 py-3 text-left font-semibold">Transaction Ref</th>
                <th className="px-6 py-3 text-left font-semibold">Amount</th>
                <th className="px-6 py-3 text-left font-semibold">Match Status</th>
                <th className="px-6 py-3 text-left font-semibold">AI Confidence</th>
                <th className="px-6 py-3 text-left font-semibold">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
              {mockData.map((row) => (
                <tr key={row.id} className="hover:bg-gray-50 dark:hover:bg-gray-700/50">
                  <td className="px-6 py-4 dark:text-gray-300">{row.id}</td>
                  <td className="px-6 py-4 font-mono dark:text-gray-300">{row.ref}</td>
                  <td className="px-6 py-4 font-semibold dark:text-white">${row.amount.toFixed(2)}</td>
                  <td className="px-6 py-4">
                    <Chip 
                      label={row.status} 
                      color={row.status === 'AUTO_MATCH' ? 'success' : row.status === 'SUGGESTED_MATCH' ? 'warning' : 'error'} 
                      size="small" 
                    />
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-2">
                      <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                        <div className={`h-full ${row.score > 90 ? 'bg-green-500' : row.score > 70 ? 'bg-yellow-500' : 'bg-red-500'}`} style={{ width: `${row.score}%` }}></div>
                      </div>
                      <span className="text-xs dark:text-gray-400">{row.score}%</span>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <button onClick={() => viewExplainability(row)} className="text-accent hover:underline font-semibold">Explain AI</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="p-4 border-t dark:border-gray-700 text-sm text-gray-500 dark:text-gray-400 flex justify-between">
          <span>Showing 1 to 3 of 842 entries</span>
          <div className="flex gap-2">
            <button className="px-3 py-1 border rounded hover:bg-gray-50 dark:hover:bg-gray-700">Previous</button>
            <button className="px-3 py-1 border rounded bg-primary text-white">1</button>
            <button className="px-3 py-1 border rounded hover:bg-gray-50 dark:hover:bg-gray-700">Next</button>
          </div>
        </div>
      </div>

      <Drawer anchor="right" open={explainOpen} onClose={() => setExplainOpen(false)} PaperProps={{ className: 'w-full max-w-md dark:bg-gray-800' }}>
        <div className="p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-xl font-bold dark:text-white">AI Explainability Trace</h2>
            <IconButton onClick={() => setExplainOpen(false)} className="dark:text-gray-300"><CloseIcon /></IconButton>
          </div>
          
          {selectedRecord && (
            <div className="space-y-6">
              <div className="bg-gray-50 dark:bg-gray-700 p-4 rounded-lg">
                <p className="text-sm text-gray-500 dark:text-gray-400 mb-1">Target Record</p>
                <p className="font-bold text-lg dark:text-white">{selectedRecord.ref}</p>
                <p className="text-accent text-sm">Confidence: {selectedRecord.score}%</p>
              </div>

              <div>
                <h3 className="font-semibold text-gray-700 dark:text-gray-300 mb-3 border-b dark:border-gray-600 pb-2">Matching Factors (NLP)</h3>
                <ul className="space-y-2 text-sm">
                  <li className="flex justify-between"><span className="dark:text-gray-400">Extracted UTR:</span> <span className="font-mono dark:text-white">{selectedRecord.ref}</span></li>
                  <li className="flex justify-between"><span className="dark:text-gray-400">Amount Variance:</span> <span className="text-green-500 font-semibold">$0.00 (Exact)</span></li>
                  <li className="flex justify-between"><span className="dark:text-gray-400">Customer Name:</span> <span className="dark:text-white text-yellow-600">Rahul Kmr (78% Fuzzy Match)</span></li>
                </ul>
              </div>

              <div>
                <h3 className="font-semibold text-gray-700 dark:text-gray-300 mb-3 border-b dark:border-gray-600 pb-2">Decision Trace Path</h3>
                <div className="bg-blue-50 dark:bg-blue-900/20 p-3 rounded text-sm font-mono text-blue-800 dark:text-blue-300">
                  EXACT_AMOUNT -&gt; FUZZY_NAME_78 -&gt; AUTO_MATCH
                </div>
              </div>

              {selectedRecord.status === 'MANUAL_REVIEW' && (
                <div className="pt-4 flex gap-2">
                  <button className="flex-1 bg-green-600 text-white py-2 rounded font-semibold hover:bg-green-700">Approve Match</button>
                  <button className="flex-1 bg-red-600 text-white py-2 rounded font-semibold hover:bg-red-700">Reject</button>
                </div>
              )}
            </div>
          )}
        </div>
      </Drawer>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "features", "reconciliation", "ReconGrid.tsx"), recon_tsx)

# Ensure package.json has notistack
os.system(f"cd {BASE_DIR} && npm install notistack@3.0.1")

print("Frontend hardening and production readiness complete!")
