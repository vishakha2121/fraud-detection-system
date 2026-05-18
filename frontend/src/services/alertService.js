import api from './api';

class AlertService {
  async getAlerts(filters = {}) {
    try {
      const response = await api.getAlerts(filters);
      return response.data;
    } catch (error) {
      console.error('Error fetching alerts:', error);
      throw error;
    }
  }

  async getAlertById(id) {
    try {
      const response = await api.getAlert(id);
      return response.data;
    } catch (error) {
      console.error(`Error fetching alert ${id}:`, error);
      throw error;
    }
  }

  async updateAlert(id, updateData) {
    try {
      const response = await api.updateAlert(id, updateData);
      return response.data;
    } catch (error) {
      console.error('Error updating alert:', error);
      throw error;
    }
  }

  async resolveAlert(id, resolutionNote = '', resolvedBy = 'system') {
    try {
      const response = await api.resolveAlert(id, { resolution_note: resolutionNote, resolved_by: resolvedBy });
      return response.data;
    } catch (error) {
      console.error('Error resolving alert:', error);
      throw error;
    }
  }

  async acknowledgeAlert(id) {
    try {
      const response = await api.acknowledgeAlert(id);
      return response.data;
    } catch (error) {
      console.error('Error acknowledging alert:', error);
      throw error;
    }
  }

  async getAlertStats() {
    try {
      const response = await api.get('/alerts/stats/summary');
      return response.data;
    } catch (error) {
      console.error('Error fetching alert stats:', error);
      throw error;
    }
  }

  async bulkResolve(alertIds, resolutionNote = '') {
    try {
      const promises = alertIds.map(id => this.resolveAlert(id, resolutionNote));
      const results = await Promise.all(promises);
      return results;
    } catch (error) {
      console.error('Error bulk resolving alerts:', error);
      throw error;
    }
  }

  async getAlertHistory(days = 30) {
    try {
      const response = await api.get('/alerts/history', { days });
      return response.data;
    } catch (error) {
      console.error('Error fetching alert history:', error);
      throw error;
    }
  }

  async getAlertTrends() {
    try {
      const response = await api.get('/dashboard/charts/alerts-trend');
      return response.data;
    } catch (error) {
      console.error('Error fetching alert trends:', error);
      throw error;
    }
  }
}

export const alertService = new AlertService();
export default alertService;