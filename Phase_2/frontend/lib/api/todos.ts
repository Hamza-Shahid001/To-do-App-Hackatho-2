/**
 * Todos API Service
 * Handles all todo-related API calls
 */

import { apiClient } from './client';
import { Todo } from '../../interfaces/Todo';

export interface CreateTodoRequest {
  title: string;
  description?: string | null;
  due_date?: string | null;
}

export interface UpdateTodoRequest {
  title?: string;
  description?: string | null;
  completed?: boolean;
  due_date?: string | null;
}

export interface MessageResponse {
  message: string;
}

export const todosApi = {
  /**
   * Get all todos for the current user
   */
  async getAll(skip: number = 0, limit: number = 100): Promise<Todo[]> {
    const params = new URLSearchParams({
      skip: skip.toString(),
      limit: limit.toString(),
    });
    return apiClient.get<Todo[]>(`/todos/?${params}`);
  },

  /**
   * Get a specific todo by ID
   */
  async getById(id: number): Promise<Todo> {
    return apiClient.get<Todo>(`/todos/${id}`);
  },

  /**
   * Create a new todo
   */
  async create(data: CreateTodoRequest): Promise<Todo> {
    return apiClient.post<Todo>('/todos/', data);
  },

  /**
   * Update a todo (full update)
   */
  async update(id: number, data: UpdateTodoRequest): Promise<Todo> {
    return apiClient.put<Todo>(`/todos/${id}`, data);
  },

  /**
   * Toggle todo completion status using PATCH endpoint
   */
  async toggleComplete(id: number): Promise<Todo> {
    return apiClient.patch<Todo>(`/todos/${id}/complete`);
  },

  /**
   * Update only the completion status (alternative to toggleComplete)
   */
  async updateCompletion(id: number, completed: boolean): Promise<Todo> {
    return apiClient.put<Todo>(`/todos/${id}`, { completed });
  },

  /**
   * Delete a todo
   */
  async delete(id: number): Promise<MessageResponse> {
    return apiClient.delete<MessageResponse>(`/todos/${id}`);
  },

  /**
   * Get todos filtered by completion status
   */
  async getByStatus(completed: boolean, skip: number = 0, limit: number = 100): Promise<Todo[]> {
    const todos = await this.getAll(skip, limit);
    return todos.filter(todo => todo.completed === completed);
  },

  /**
   * Get active (incomplete) todos
   */
  async getActive(skip: number = 0, limit: number = 100): Promise<Todo[]> {
    return this.getByStatus(false, skip, limit);
  },

  /**
   * Get completed todos
   */
  async getCompleted(skip: number = 0, limit: number = 100): Promise<Todo[]> {
    return this.getByStatus(true, skip, limit);
  },
};
