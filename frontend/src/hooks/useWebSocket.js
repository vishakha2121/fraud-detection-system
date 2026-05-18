import { useState, useEffect, useCallback, useRef } from 'react';
import { websocketService } from '../services/websocket';

export const useWebSocket = (url, options = {}) => {
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState(null);
  const [error, setError] = useState(null);
  const messageHandlers = useRef(new Map());

  useEffect(() => {
    // Set up event handlers
    const onConnected = () => {
      setIsConnected(true);
      setError(null);
      if (options.onConnected) options.onConnected();
    };

    const onDisconnected = () => {
      setIsConnected(false);
      if (options.onDisconnected) options.onDisconnected();
    };

    const onMessage = (data) => {
      setLastMessage(data);
      if (options.onMessage) options.onMessage(data);
      
      // Call specific handlers based on message type
      if (data.type && messageHandlers.current.has(data.type)) {
        messageHandlers.current.get(data.type).forEach(handler => handler(data.data));
      }
    };

    const onError = (err) => {
      setError(err);
      if (options.onError) options.onError(err);
    };

    // Register listeners
    websocketService.on('connected', onConnected);
    websocketService.on('disconnected', onDisconnected);
    websocketService.on('message', onMessage);
    websocketService.on('error', onError);

    // Connect
    websocketService.connect(url);

    // Cleanup
    return () => {
      websocketService.off('connected', onConnected);
      websocketService.off('disconnected', onDisconnected);
      websocketService.off('message', onMessage);
      websocketService.off('error', onError);
      
      if (options.autoDisconnect !== false) {
        websocketService.disconnect();
      }
    };
  }, [url]);

  const sendMessage = useCallback((data) => {
    websocketService.send(data);
  }, []);

  const subscribeToType = useCallback((type, handler) => {
    if (!messageHandlers.current.has(type)) {
      messageHandlers.current.set(type, new Set());
    }
    messageHandlers.current.get(type).add(handler);
    
    return () => {
      if (messageHandlers.current.has(type)) {
        messageHandlers.current.get(type).delete(handler);
      }
    };
  }, []);

  return {
    isConnected,
    lastMessage,
    error,
    sendMessage,
    subscribeToType
  };
};

export default useWebSocket;