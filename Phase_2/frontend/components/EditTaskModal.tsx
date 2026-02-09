'use client';

import Modal from './Modal';
import TaskForm from './TaskForm';
import { Todo } from '../interfaces/Todo';

interface EditTaskModalProps {
  isOpen: boolean;
  onClose: () => void;
  task: Todo;
  onSuccess: () => void;
}

export default function EditTaskModal({
  isOpen,
  onClose,
  task,
  onSuccess,
}: EditTaskModalProps) {
  const handleSuccess = () => {
    onSuccess();
    onClose();
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} size="lg">
      <TaskForm
        mode="edit"
        initialData={task}
        onSuccess={handleSuccess}
        onCancel={onClose}
      />
    </Modal>
  );
}
