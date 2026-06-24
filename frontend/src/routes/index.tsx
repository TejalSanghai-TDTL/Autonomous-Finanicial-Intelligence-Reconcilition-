import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useSelector } from 'react-redux';
import { RootState } from '../store';

import Login from '../features/auth/Login';
import Dashboard from '../features/dashboard/Dashboard';
import Uploads from '../features/uploads/UploadManager';
import Reconciliation from '../features/reconciliation/ReconGrid';
import Fraud from '../features/fraud/FraudAlerts';
import Layout from '../shared/Layout';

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
