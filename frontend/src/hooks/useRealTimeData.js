import { useState, useEffect, useCallback } from 'react';
import { useWebSocket } from './useWebSocket';

export const useRealTimeData = (topics = []) => {
  const [data, setData] = useState({});
  const [updates, setUpdates] = useState([]);
  const { isConnected, lastMessage, subscribeToType } = useWebSocket('/ws/alerts');

  useEffect(() => {
    topics.forEach(topic => {
      const unsubscribe = subscribeToType(topic, (newData) => {
        setData(prev => ({
          ...prev,
          [topic]: newData
        }));
        
        setUpdates(prev => [
          { topic, data: newData, timestamp: new Date() },
          ...prev
        ].slice(0, 50));
      });
      
      return unsubscribe;
    });
  }, [topics]);

  const getLatest = useCallback((topic) => {
    return data[topic];
  }, [data]);

  const getUpdates = useCallback((topic = null) => {
    if (topic) {
      return updates.filter(u => u.topic === topic);
    }
    return updates;
  }, [updates]);

  const clearUpdates = useCallback(() => {
    setUpdates([]);
  }, []);

  return {
    isConnected,
    data,
    updates,
    getLatest,
    getUpdates,
    clearUpdates
  };
};

export default useRealTimeData;