import api from './api';

export const stationService = {
  list: (params = {}) => api.get('/stations', { params }),
  details: (id) => api.get(`/stations/${id}`),
};
