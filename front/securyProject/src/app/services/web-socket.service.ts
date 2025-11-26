import { Injectable } from '@angular/core';
import { Subject } from 'rxjs';

export interface DetectionMessage {
  type: string;
  data: {
    name: string;
    risk: string;
    confidence: number;
    age: string;
    personality: string;
    antecedents: string;
  };
  timestamp: string;
  server_time: string;
}

@Injectable({
  providedIn: 'root'
})
export class WebSocketService {
  private socket!: WebSocket;
  private messageSubject = new Subject<DetectionMessage>();
  public messages$ = this.messageSubject.asObservable();
  
  private connectionStatus = new Subject<boolean>();
  public connectionStatus$ = this.connectionStatus.asObservable();

  constructor() {
    this.connect();
  }

  private connect(): void {
    try {
      this.socket = new WebSocket('ws://localhost:8765');
      
      this.socket.onopen = (event) => {
        console.log('Conectado al servidor WebSocket');
        this.connectionStatus.next(true);
      };

      this.socket.onmessage = (event) => {
        try {
          const message: DetectionMessage = JSON.parse(event.data);
          this.messageSubject.next(message);
        } catch (error) {
          console.error('Error parseando mensaje:', error);
        }
      };

      this.socket.onclose = (event) => {
        console.log('❌ Conexión WebSocket cerrada');
        this.connectionStatus.next(false);
      };

      this.socket.onerror = (error) => {
        console.error('Error WebSocket:', error);
        this.connectionStatus.next(false);
      };

    } catch (error) {
      console.error('Error creando WebSocket:', error);
    }
  }

  public disconnect(): void {
    if (this.socket) {
      this.socket.close();
    }
  }
}