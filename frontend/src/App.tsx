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
