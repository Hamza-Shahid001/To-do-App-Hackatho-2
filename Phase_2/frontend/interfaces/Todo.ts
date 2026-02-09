export interface Todo {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  due_date: string | null;
  owner_id: number;
  created_at: string;
  updated_at: string;
}
