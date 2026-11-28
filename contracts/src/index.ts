export interface HealthResponse {
  status: 'ok';
}

export interface MainTicketListItem {
  id: number;
  title: string;
  description: string | null;
  createdAt: string;
}
