/**
 * WebSocket Hook for Real-Time Data Streaming
 * 
 * Manages WebSocket connection to backend and provides:
 * - Automatic reconnection
 * - Message buffering
 * - Connection state management
 * - Type-safe data handling
 */

import { useEffect, useState, useCallback, useRef } from 'react';
import { StreamMessage } from '@/types';

const WS_URL = 'ws://localhost:8000/stream';
const RECONNECT_DELAY = 3000;
const MAX_MESSAGES_BUFFER = 100;

export interface UseWebSocketReturn {
  messages: Map<string, StreamMessage>;
  latestMessage: StreamMessage | null;
  connectionStatus: 'connecting' | 'connected' | 'disconnected' | 'error';
  error: string | null;
}

export function useWebSocket(): UseWebSocketReturn {
  const [messages, setMessages] = useState<Map<string, StreamMessage>>(new Map());
  const [latestMessage, setLatestMessage] = useState<StreamMessage | null>(null);
  const [connectionStatus, setConnectionStatus] = useState<'connecting' | 'connected' | 'disconnected' | 'error'>('connecting');
  const [error, setError] = useState<string | null>(null);
  
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const isCleanupRef = useRef(false);

  const connect = useCallback(() => {
    if (isCleanupRef.current) return;

    try {
      setConnectionStatus('connecting');
      setError(null);

      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('[WebSocket] Connected');
        setConnectionStatus('connected');
        setError(null);
      };

      ws.onmessage = (event) => {
        try {
          const message: StreamMessage = JSON.parse(event.data);
          
          // Debug logging
          if (message.analysis.has_anomaly) {
            console.log(`[ANOMALY] ${message.device_id}:`, message.analysis);
          }
          
          setLatestMessage(message);
          
          setMessages((prev) => {
            const updated = new Map(prev);
            updated.set(message.device_id, message);
            
            // Limit buffer size
            if (updated.size > MAX_MESSAGES_BUFFER) {
              const firstKey = updated.keys().next().value;
              updated.delete(firstKey);
            }
            
            return updated;
          });
        } catch (err) {
          console.error('[WebSocket] Error parsing message:', err);
        }
      };

      ws.onerror = (event) => {
        console.error('[WebSocket] Error:', event);
        setConnectionStatus('error');
        setError('WebSocket connection error');
      };

      ws.onclose = () => {
        console.log('[WebSocket] Disconnected');
        setConnectionStatus('disconnected');
        wsRef.current = null;

        // Attempt reconnection if not cleanup
        if (!isCleanupRef.current) {
          reconnectTimeoutRef.current = setTimeout(() => {
            console.log('[WebSocket] Attempting reconnection...');
            connect();
          }, RECONNECT_DELAY);
        }
      };
    } catch (err) {
      console.error('[WebSocket] Connection error:', err);
      setConnectionStatus('error');
      setError(err instanceof Error ? err.message : 'Unknown error');
    }
  }, []);

  useEffect(() => {
    isCleanupRef.current = false;
    connect();

    return () => {
      isCleanupRef.current = true;
      
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [connect]);

  return {
    messages,
    latestMessage,
    connectionStatus,
    error,
  };
}
