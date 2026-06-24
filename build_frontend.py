import os

BASE_DIR = r"C:\Users\Admin\Autonomous Financial Intelligence\frontend"

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# 1. Package configuration files
package_json = """
{
  "name": "autonomous-finance-ui",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "@emotion/react": "^11.11.0",
    "@emotion/styled": "^11.11.0",
    "@mui/icons-material": "^5.14.0",
    "@mui/material": "^5.14.0",
    "@reduxjs/toolkit": "^1.9.5",
    "axios": "^1.4.0",
    "chart.js": "^4.3.0",
    "react": "^18.2.0",
    "react-chartjs-2": "^5.2.0",
    "react-dom": "^18.2.0",
    "react-redux": "^8.1.0",
    "react-router-dom": "^6.14.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.15",
    "@types/react-dom": "^18.2.7",
    "@vitejs/plugin-react": "^4.0.3",
    "autoprefixer": "^10.4.14",
    "postcss": "^8.4.24",
    "tailwindcss": "^3.3.2",
    "typescript": "^5.0.2",
    "vite": "^4.4.5"
  }
}
"""
write_file(os.path.join(BASE_DIR, "package.json"), package_json)

vite_config = """
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': 'http://localhost:8000',
      '/ai': 'http://localhost:8001'
    }
  }
})
"""
write_file(os.path.join(BASE_DIR, "vite.config.ts"), vite_config)

tailwind_config = """
/** @type {import('tailwindcss').Config} */
export default {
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

postcss_config = """
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
"""
write_file(os.path.join(BASE_DIR, "postcss.config.js"), postcss_config)

tsconfig = """
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
"""
write_file(os.path.join(BASE_DIR, "tsconfig.json"), tsconfig)
write_file(os.path.join(BASE_DIR, "tsconfig.node.json"), """{"compilerOptions": {"composite": true, "skipLibCheck": true, "module": "ESNext", "moduleResolution": "bundler"}}""")

index_html = """
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Autonomous Financial Intelligence Platform</title>
  </head>
  <body class="bg-gray-50 text-gray-900 font-sans">
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
"""
write_file(os.path.join(BASE_DIR, "index.html"), index_html)

# 2. Source Code Boilerplate
main_tsx = """
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'
import './index.css'
import { Provider } from 'react-redux'
import { store } from './store'
import { BrowserRouter } from 'react-router-dom'
import { ThemeProvider, createTheme } from '@mui/material/styles'

const theme = createTheme({
  palette: {
    primary: { main: '#1e3a8a' },
    secondary: { main: '#0f172a' },
  },
});

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <Provider store={store}>
      <ThemeProvider theme={theme}>
        <BrowserRouter>
          <App />
        </BrowserRouter>
      </ThemeProvider>
    </Provider>
  </React.StrictMode>,
)
"""
write_file(os.path.join(BASE_DIR, "src", "main.tsx"), main_tsx)

app_tsx = """
import React from 'react';
import AppRoutes from './routes';

function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <AppRoutes />
    </div>
  );
}

export default App;
"""
write_file(os.path.join(BASE_DIR, "src", "App.tsx"), app_tsx)

index_css = """
@tailwind base;
@tailwind components;
@tailwind utilities;
"""
write_file(os.path.join(BASE_DIR, "src", "index.css"), index_css)

# 3. Core API Interceptors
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
    return Promise.reject(error);
  }
);
"""
write_file(os.path.join(BASE_DIR, "src", "core", "api.ts"), api_ts)

# 4. Redux Store
store_index = """
import { configureStore } from '@reduxjs/toolkit';
import authReducer from './authSlice';

export const store = configureStore({
  reducer: {
    auth: authReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
"""
write_file(os.path.join(BASE_DIR, "src", "store", "index.ts"), store_index)

auth_slice = """
import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface AuthState {
  token: string | null;
  role: string | null;
  username: string | null;
}

const initialState: AuthState = {
  token: localStorage.getItem('token'),
  role: localStorage.getItem('role'),
  username: localStorage.getItem('username'),
};

export const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setCredentials: (state, action: PayloadAction<{token: string, role: string, username: string}>) => {
      state.token = action.payload.token;
      state.role = action.payload.role;
      state.username = action.payload.username;
      localStorage.setItem('token', action.payload.token);
      localStorage.setItem('role', action.payload.role);
      localStorage.setItem('username', action.payload.username);
    },
    logout: (state) => {
      state.token = null;
      state.role = null;
      state.username = null;
      localStorage.clear();
    },
  },
});

export const { setCredentials, logout } = authSlice.actions;
export default authSlice.reducer;
"""
write_file(os.path.join(BASE_DIR, "src", "store", "authSlice.ts"), auth_slice)

# 5. Routing Architecture
routes_tsx = """
import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useSelector } from 'react-redux';
import { RootState } from '../store';

// Lazy loaded components for performance
const Login = React.lazy(() => import('../features/auth/Login'));
const Dashboard = React.lazy(() => import('../features/dashboard/Dashboard'));
const Uploads = React.lazy(() => import('../features/uploads/UploadManager'));
const Reconciliation = React.lazy(() => import('../features/reconciliation/ReconGrid'));
const Fraud = React.lazy(() => import('../features/fraud/FraudAlerts'));
const Layout = React.lazy(() => import('../shared/Layout'));

const ProtectedRoute = ({ children, allowedRoles }: { children: JSX.Element, allowedRoles: string[] }) => {
  const { token, role } = useSelector((state: RootState) => state.auth);
  if (!token) return <Navigate to="/login" />;
  if (role && !allowedRoles.includes(role) && !allowedRoles.includes('ALL')) {
    return <Navigate to="/dashboard" />; // Redirect unauthorized
  }
  return children;
};

export default function AppRoutes() {
  return (
    <React.Suspense fallback={<div className="p-8 text-center">Loading...</div>}>
      <Routes>
        <Route path="/login" element={<Login />} />
        
        <Route path="/" element={
          <ProtectedRoute allowedRoles={['ALL']}>
            <Layout />
          </ProtectedRoute>
        }>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<Dashboard />} />
          
          <Route path="uploads" element={
            <ProtectedRoute allowedRoles={['SUPER_ADMIN', 'OPERATIONS_ADMIN']}>
              <Uploads />
            </ProtectedRoute>
          } />
          
          <Route path="reconciliation" element={
            <ProtectedRoute allowedRoles={['SUPER_ADMIN', 'OPERATIONS_ADMIN']}>
              <Reconciliation />
            </ProtectedRoute>
          } />
          
          <Route path="fraud" element={
            <ProtectedRoute allowedRoles={['SUPER_ADMIN', 'AUDITOR']}>
              <Fraud />
            </ProtectedRoute>
          } />
        </Route>
      </Routes>
    </React.Suspense>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "routes", "index.tsx"), routes_tsx)

# 6. Basic Layout Component
layout_tsx = """
import React from 'react';
import { Outlet, Link, useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { logout } from '../store/authSlice';
import { RootState } from '../store';

export default function Layout() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { username, role } = useSelector((state: RootState) => state.auth);

  const handleLogout = () => {
    dispatch(logout());
    navigate('/login');
  };

  return (
    <div className="flex h-screen bg-gray-50">
      <aside className="w-64 bg-primary text-white flex flex-col">
        <div className="p-4 text-xl font-bold border-b border-blue-800">AutoFin Intel</div>
        <nav className="flex-1 p-4 space-y-2">
          <Link to="/dashboard" className="block py-2 px-4 rounded hover:bg-blue-800">Dashboard</Link>
          {['SUPER_ADMIN', 'OPERATIONS_ADMIN'].includes(role || '') && (
            <>
              <Link to="/uploads" className="block py-2 px-4 rounded hover:bg-blue-800">Upload Data</Link>
              <Link to="/reconciliation" className="block py-2 px-4 rounded hover:bg-blue-800">Reconciliation</Link>
            </>
          )}
          {['SUPER_ADMIN', 'AUDITOR'].includes(role || '') && (
            <Link to="/fraud" className="block py-2 px-4 rounded hover:bg-blue-800">Fraud Alerts</Link>
          )}
        </nav>
        <div className="p-4 border-t border-blue-800 text-sm">
          <p>Logged in as: {username}</p>
          <p className="text-blue-300">{role}</p>
          <button onClick={handleLogout} className="mt-2 text-red-300 hover:text-red-100">Logout</button>
        </div>
      </aside>
      <main className="flex-1 overflow-auto p-8">
        <Outlet />
      </main>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "shared", "Layout.tsx"), layout_tsx)

# Create empty feature folders to complete the architecture request
for feature in ["auth", "dashboard", "uploads", "reconciliation", "fraud", "exceptions", "reports", "audit-logs"]:
    os.makedirs(os.path.join(BASE_DIR, "src", "features", feature), exist_ok=True)
    
login_tsx = """
import React from 'react';
import { useDispatch } from 'react-redux';
import { setCredentials } from '../../store/authSlice';
import { useNavigate } from 'react-router-dom';

export default function Login() {
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    // Mock login for scaffold
    dispatch(setCredentials({ token: 'mock-jwt-token', role: 'SUPER_ADMIN', username: 'admin' }));
    navigate('/dashboard');
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100">
      <div className="max-w-md w-full bg-white rounded-lg shadow-md p-8">
        <h2 className="text-2xl font-bold text-center text-primary mb-6">AutoFin Login</h2>
        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Username</label>
            <input type="text" required className="mt-1 block w-full rounded-md border-gray-300 shadow-sm p-2 border" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Password</label>
            <input type="password" required className="mt-1 block w-full rounded-md border-gray-300 shadow-sm p-2 border" />
          </div>
          <button type="submit" className="w-full bg-primary text-white p-2 rounded-md hover:bg-blue-800">
            Sign In
          </button>
        </form>
      </div>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "features", "auth", "Login.tsx"), login_tsx)

dashboard_tsx = """
import React from 'react';

export default function Dashboard() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Enterprise Analytics Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white p-4 rounded shadow border-t-4 border-accent">
          <h3 className="text-gray-500 text-sm font-semibold">Total Transactions</h3>
          <p className="text-2xl font-bold">142,593</p>
        </div>
        <div className="bg-white p-4 rounded shadow border-t-4 border-success">
          <h3 className="text-gray-500 text-sm font-semibold">Reconciliation Match Rate</h3>
          <p className="text-2xl font-bold">94.2%</p>
        </div>
        <div className="bg-white p-4 rounded shadow border-t-4 border-warning">
          <h3 className="text-gray-500 text-sm font-semibold">Pending Exceptions</h3>
          <p className="text-2xl font-bold">842</p>
        </div>
        <div className="bg-white p-4 rounded shadow border-t-4 border-error">
          <h3 className="text-gray-500 text-sm font-semibold">Fraud Alerts</h3>
          <p className="text-2xl font-bold">14</p>
        </div>
      </div>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "features", "dashboard", "Dashboard.tsx"), dashboard_tsx)

uploads_tsx = """
import React from 'react';

export default function UploadManager() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Upload Management</h1>
      <div className="bg-white p-8 rounded border-dashed border-2 border-gray-300 text-center">
        <p className="text-gray-500 mb-4">Drag and drop LMS CSV or Bank Statement files here</p>
        <button className="bg-primary text-white px-4 py-2 rounded">Select Files</button>
      </div>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "features", "uploads", "UploadManager.tsx"), uploads_tsx)

recon_tsx = """
import React from 'react';

export default function ReconGrid() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Reconciliation & Exceptions</h1>
      <div className="bg-white p-4 rounded shadow overflow-x-auto">
        <table className="min-w-full">
          <thead>
            <tr className="bg-gray-100 text-left">
              <th className="p-3 font-semibold text-gray-700">Ref ID</th>
              <th className="p-3 font-semibold text-gray-700">Amount</th>
              <th className="p-3 font-semibold text-gray-700">Match Status</th>
              <th className="p-3 font-semibold text-gray-700">Confidence</th>
              <th className="p-3 font-semibold text-gray-700">Action</th>
            </tr>
          </thead>
          <tbody>
            <tr className="border-b">
              <td className="p-3">TRX-9821</td>
              <td className="p-3">$145.00</td>
              <td className="p-3"><span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">AUTO_MATCH</span></td>
              <td className="p-3">98.5%</td>
              <td className="p-3"><button className="text-blue-600 hover:underline">View Explainability</button></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "features", "reconciliation", "ReconGrid.tsx"), recon_tsx)

fraud_tsx = """
import React from 'react';

export default function FraudAlerts() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Fraud & Anomaly Detection</h1>
      <div className="bg-white p-4 rounded shadow border-l-4 border-error">
        <h3 className="font-bold text-red-700">CRITICAL: Duplicate UTR Detected</h3>
        <p className="text-gray-600">Transaction Ref: UTR99827361 was processed twice in batch #1029.</p>
      </div>
    </div>
  );
}
"""
write_file(os.path.join(BASE_DIR, "src", "features", "fraud", "FraudAlerts.tsx"), fraud_tsx)

print("Frontend architecture scaffolded successfully!")
