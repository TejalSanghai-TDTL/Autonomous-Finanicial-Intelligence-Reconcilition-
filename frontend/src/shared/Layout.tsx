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
