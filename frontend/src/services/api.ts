import axios, { AxiosInstance } from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  register: (data: any) => api.post('/auth/register', data),
  refresh: (token: string) => api.post('/auth/refresh', { token }),
};

// Users API
export const usersAPI = {
  getCurrentUser: () => api.get('/users/me'),
  updateCurrentUser: (data: any) => api.put('/users/me', data),
};

// Properties API
export const propertiesAPI = {
  list: (page = 1, size = 20) =>
    api.get('/properties', { params: { page, size } }),
  get: (id: number) => api.get(`/properties/${id}`),
  create: (data: any) => api.post('/properties', data),
  update: (id: number, data: any) => api.put(`/properties/${id}`, data),
  delete: (id: number) => api.delete(`/properties/${id}`),
  uploadImage: (propertyId: number, file: File, roomType?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    if (roomType) formData.append('room_type', roomType);
    return api.post(`/properties/${propertyId}/images`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  deleteImage: (propertyId: number, imageId: number) =>
    api.delete(`/properties/${propertyId}/images/${imageId}`),
  reorderImages: (propertyId: number, imageOrder: number[]) =>
    api.put(`/properties/${propertyId}/images/reorder`, imageOrder),
  analyze: (propertyId: number) =>
    api.post(`/properties/${propertyId}/analyze`),
};

// Tours API
export const toursAPI = {
  list: (page = 1, size = 20) =>
    api.get('/tours', { params: { page, size } }),
  get: (id: number) => api.get(`/tours/${id}`),
  generate: (data: any) => api.post('/tours/generate', data),
  update: (id: number, data: any) => api.put(`/tours/${id}`, data),
  delete: (id: number) => api.delete(`/tours/${id}`),
  analyze: (propertyId: number) => api.post(`/tours/${propertyId}/analyze`),
  view: (id: number) => api.get(`/tours/${id}/view`),
  regenerate: (id: number) => api.post(`/tours/${id}/regenerate`),
  getStats: () => api.get('/tours/stats'),
};

export default api;
