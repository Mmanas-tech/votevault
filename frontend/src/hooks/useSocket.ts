import { useEffect, useRef, useState } from "react";
import { io, Socket } from "socket.io-client";
import { SOCKET_URL } from "../utils/constants";

export const useSocket = (electionId?: string) => {
  const socketRef = useRef<Socket | null>(null);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    const socket = io(SOCKET_URL, {
      transports: ["websocket", "polling"],
      reconnectionAttempts: 5,
      reconnectionDelay: 1000,
    });

    socketRef.current = socket;

    socket.on("connect", () => setIsConnected(true));
    socket.on("disconnect", () => setIsConnected(false));

    if (electionId) {
      socket.on("connect", () => {
        socket.emit("join_election", { election_id: electionId });
      });
      // Also emit if already connected
      if (socket.connected) {
        socket.emit("join_election", { election_id: electionId });
      }
    }

    return () => {
      socket.disconnect();
      socketRef.current = null;
    };
  }, [electionId]);

  return { socketRef, isConnected };
};
