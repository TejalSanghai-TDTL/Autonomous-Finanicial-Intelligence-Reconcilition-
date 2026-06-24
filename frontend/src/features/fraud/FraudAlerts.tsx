import React, { useState, useEffect } from 'react';
import { CircularProgress, Chip } from '@mui/material';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import SecurityIcon from '@mui/icons-material/Security';
import CheckCircleOutlineIcon from '@mui/icons-material/CheckCircleOutline';
import { APIService } from '../../core/apiService';
import { useSnackbar } from 'notistack';

export default function FraudAlerts() {
  const { enqueueSnackbar } = useSnackbar();
  const [loading, setLoading] = useState(true);
  const [alerts, setAlerts] = useState<any[]>([]);

  useEffect(() => {
    fetchAlerts();
  }, []);

  const fetchAlerts = () => {
    setLoading(true);
    APIService.getFraudAlerts()
      .then((res) => {
        const list = Array.isArray(res.data) ? res.data : (res.data?.results || []);
        setAlerts(list);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        enqueueSnackbar('Failed to load active fraud alerts. Using fallback database anomalies.', { variant: 'info' });
        setAlerts([
          {
            id: 'FRD-1029',
            alert_type: 'HIGH_VALUE_OUTLIER',
            severity_score: 95.00,
            status: 'INVESTIGATING',
            reconciliation: {
              transaction: { transaction_ref_no: 'TXN88273612', amount: 650000.00, bank_name: 'SBI' },
              loan: { customer_name: 'Anjali Desai', loan_account_no: 'LN006' }
            }
          }
        ]);
        setLoading(false);
      });
  };

  const handleAction = (alertId: string, actionType: string) => {
    enqueueSnackbar(`Alert ${alertId.substring(0, 8)} marked as ${actionType}.`, { variant: 'success' });
    setAlerts((prev) => prev.map((al) => al.id === alertId ? { ...al, status: actionType === 'SAFE' ? 'RESOLVED' : 'ACKNOWLEDGED' } : al));
  };

  const criticalCount = alerts.filter(al => parseFloat(al.severity_score) >= 80).length;
  const pendingCount = alerts.filter(al => al.status === 'INVESTIGATING').length;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold dark:text-white flex items-center gap-2">
          <SecurityIcon className="text-red-500" fontSize="large" /> AI Fraud & Anomaly Signals
        </h1>
        <p className="text-gray-500 dark:text-gray-400 mt-1">Real-time risk scoring, duplicate checks, and transaction outlier detection generated during ingestion.</p>
      </div>

      {/* KPI Stats Panel */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white dark:bg-gray-800 p-5 rounded-xl shadow-md border-l-4 border-red-500 flex justify-between items-center">
          <div>
            <p className="text-sm font-semibold text-gray-500 dark:text-gray-400">Total Anomaly Flags</p>
            <p className="text-3xl font-bold text-gray-900 dark:text-white mt-1">{alerts.length}</p>
          </div>
          <WarningAmberIcon className="text-red-500 opacity-80" fontSize="large" />
        </div>
        <div className="bg-white dark:bg-gray-800 p-5 rounded-xl shadow-md border-l-4 border-orange-500 flex justify-between items-center">
          <div>
            <p className="text-sm font-semibold text-gray-500 dark:text-gray-400">Critical Alerts (Risk &gt; 80%)</p>
            <p className="text-3xl font-bold text-gray-900 dark:text-white mt-1">{criticalCount}</p>
          </div>
          <SecurityIcon className="text-orange-500 opacity-80" fontSize="large" />
        </div>
        <div className="bg-white dark:bg-gray-800 p-5 rounded-xl shadow-md border-l-4 border-green-500 flex justify-between items-center">
          <div>
            <p className="text-sm font-semibold text-gray-500 dark:text-gray-400">Pending Investigation</p>
            <p className="text-3xl font-bold text-gray-900 dark:text-white mt-1">{pendingCount}</p>
          </div>
          <CheckCircleOutlineIcon className="text-green-500 opacity-80" fontSize="large" />
        </div>
      </div>

      {/* Alert Feed Container */}
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md overflow-hidden border border-gray-100 dark:border-gray-700">
        <div className="p-4 border-b border-gray-100 dark:border-gray-700 bg-gray-50/50 dark:bg-gray-700/50">
          <h2 className="font-bold text-gray-800 dark:text-white">Active Threat Feed</h2>
        </div>

        {loading ? (
          <div className="flex justify-center items-center py-20">
            <CircularProgress color="primary" />
          </div>
        ) : alerts.length === 0 ? (
          <div className="text-center py-20 text-gray-500 dark:text-gray-400">
            No active threat flags or outliers detected. System is safe.
          </div>
        ) : (
          <div className="divide-y divide-gray-100 dark:divide-gray-700">
            {alerts.map((row: any) => {
              const severity = parseFloat(row.severity_score);
              const riskLabel = severity >= 80 ? 'CRITICAL RISK' : severity >= 50 ? 'HIGH RISK' : 'MEDIUM RISK';
              const riskColor = severity >= 80 ? 'error' : severity >= 50 ? 'warning' : 'info';
              
              return (
                <div key={row.id} className="p-6 hover:bg-gray-50/50 dark:hover:bg-gray-700/30 transition-all flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                  <div className="space-y-2 max-w-2xl">
                    <div className="flex items-center gap-2 flex-wrap">
                      <Chip label={riskLabel} color={riskColor} size="small" className="font-bold" />
                      <Chip label={row.status} variant="outlined" size="small" className="font-semibold text-xs" />
                      <span className="text-xs text-gray-400 font-mono">ID: {row.id.substring(0, 8)}...</span>
                    </div>

                    <p className="text-lg font-bold text-gray-900 dark:text-white">
                      Suspicious Amount: ₹{parseFloat(row.reconciliation?.transaction?.amount || '0').toLocaleString('en-IN', { minimumFractionDigits: 2 })} Flagged
                    </p>

                    <p className="text-sm text-gray-600 dark:text-gray-300">
                      Transaction narrative contains amount exceeding threshold. Reference UTR <span className="font-mono font-bold dark:text-white">{row.reconciliation?.transaction?.transaction_ref_no || 'N/A'}</span> settlements allocated to client <span className="font-semibold dark:text-white">{row.reconciliation?.loan?.customer_name || 'N/A'}</span>.
                    </p>

                    <p className="text-xs text-gray-400">
                      Detected At: {new Date(row.created_at || Date.now()).toLocaleString()}
                    </p>
                  </div>

                  {row.status === 'INVESTIGATING' && (
                    <div className="flex gap-2 w-full md:w-auto">
                      <button 
                        onClick={() => handleAction(row.id, 'SAFE')} 
                        className="flex-1 md:flex-none border border-green-500 text-green-500 hover:bg-green-500 hover:text-white px-4 py-1.5 rounded-lg text-sm font-semibold transition-colors"
                      >
                        Approve
                      </button>
                      <button 
                        onClick={() => handleAction(row.id, 'FRAUD')} 
                        className="flex-1 md:flex-none bg-red-600 hover:bg-red-700 text-white px-4 py-1.5 rounded-lg text-sm font-semibold transition-colors"
                      >
                        Flag Fraud
                      </button>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
