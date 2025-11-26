import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { OnInit, OnDestroy } from '@angular/core';
import { WebSocketService } from './services/web-socket.service';
import { DetectionMessage } from './services/web-socket.service';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, CommonModule],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent implements OnInit, OnDestroy {
  title = 'Sistema de Reconocimiento Facial';
  isConnected = false;
  detections: DetectionMessage[] = [];
  
  private connectionSubscription!: Subscription;
  private messagesSubscription!: Subscription;

  constructor(private websocketService: WebSocketService) {}

  ngOnInit(): void {
    this.connectionSubscription = this.websocketService.connectionStatus$
      .subscribe(connected => {
        this.isConnected = connected;
        console.log('Estado conexión:', connected);
      });

    // Suscribirse a los mensajes de detección
    this.messagesSubscription = this.websocketService.messages$
      .subscribe(message => {
        this.handleIncomingMessage(message);
      });
  }

  private handleIncomingMessage(message: DetectionMessage): void {
    if (message.type === 'face_detected') {
      this.detections.unshift(message);
      
      if (this.detections.length > 10) {
        this.detections = this.detections.slice(0, 10);
      }

      console.log('Nueva detección:', message.data.name);
    }
  }

  getRiskColor(risk: string): string {
    switch (risk.toLowerCase()) {
      case 'alto': return '#dc3545';
      case 'medio': return '#ffc107';
      case 'bajo': return '#198754';
      default: return '#6c757d';
    }
  }

  getRiskBorder(risk: string): string {
    const color = this.getRiskColor(risk);
    return `4px solid ${color}`;
  }

  getRiskBadgeColor(risk: string): string {
    return this.getRiskColor(risk);
  }

  getRiskText(risk: string): string {
    switch (risk.toLowerCase()) {
      case 'alto': return 'Alto Riesgo';
      case 'medio': return 'Riesgo Medio';
      case 'bajo': return 'Bajo Riesgo';
      default: return risk;
    }
  }

  clearDetections(): void {
    this.detections = [];
  }

  ngOnDestroy(): void {
    if (this.connectionSubscription) {
      this.connectionSubscription.unsubscribe();
    }
    if (this.messagesSubscription) {
      this.messagesSubscription.unsubscribe();
    }
    this.websocketService.disconnect();
  }
}

