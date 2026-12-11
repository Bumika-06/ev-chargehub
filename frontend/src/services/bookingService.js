import api from './api';

export const bookingService = {
  list: () => api.get('/bookings'),
  create: (data) => api.post('/bookings', data),
  cancel: (id) => api.post(`/bookings/${id}/cancel`),
  startSession: (booking_id) => api.post('/sessions/start', { booking_id }),
  completeSession: (id, energy_kwh) => api.post(`/sessions/${id}/complete`, { energy_kwh }),
  simulatePayment: (id, method) => api.post(`/payments/${id}/simulate`, { method }),
  receipt: (id) => api.get(`/payments/${id}/receipt`),
};
