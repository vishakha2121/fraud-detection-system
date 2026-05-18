import api from './api';

class ModelService {
  async getModelInfo() {
    try {
      const response = await api.getModelInfo();
      return response.data;
    } catch (error) {
      console.error('Error fetching model info:', error);
      throw error;
    }
  }

  async getModelMetrics() {
    try {
      const response = await api.getModelMetrics();
      return response.data;
    } catch (error) {
      console.error('Error fetching model metrics:', error);
      throw error;
    }
  }

  async retrainModel() {
    try {
      const response = await api.retrainModel();
      return response.data;
    } catch (error) {
      console.error('Error retraining model:', error);
      throw error;
    }
  }

  async updateThreshold(threshold) {
    try {
      const response = await api.updateThreshold(threshold);
      return response.data;
    } catch (error) {
      console.error('Error updating threshold:', error);
      throw error;
    }
  }

  async getFeatureImportance() {
    try {
      const response = await api.getFeatureImportance();
      return response.data;
    } catch (error) {
      console.error('Error fetching feature importance:', error);
      throw error;
    }
  }

  async getConfusionMatrix(days = 30) {
    try {
      const response = await api.getConfusionMatrix({ days });
      return response.data;
    } catch (error) {
      console.error('Error fetching confusion matrix:', error);
      throw error;
    }
  }

  async getROCCurve() {
    try {
      const response = await api.get('/model/roc-data');
      return response.data;
    } catch (error) {
      console.error('Error fetching ROC curve:', error);
      throw error;
    }
  }

  async getPerformanceMetrics() {
    try {
      const response = await api.get('/dashboard/metrics/performance');
      return response.data;
    } catch (error) {
      console.error('Error fetching performance metrics:', error);
      throw error;
    }
  }

  async predictBatch(features) {
    try {
      const response = await api.post('/model/predict-batch', features);
      return response.data;
    } catch (error) {
      console.error('Error batch prediction:', error);
      throw error;
    }
  }
}

export const modelService = new ModelService();
export default modelService;