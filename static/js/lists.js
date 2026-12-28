const todoForm = document.querySelector('#todo-form');
const todoInput = document.querySelector('#todo-input');
const todoList = document.querySelector('#todo-list');

async function api(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error || 'Request failed');
  }
  return response.status === 204 ? null : response.json();
}

async function loadTodos() {
  try {
    const data = await api('/api/todos');
    todoList.replaceChildren();
    if (!data.todos.length) {
      const empty = document.createElement('li');
      empty.className = 'empty-state';
      empty.textContent = 'Nothing on your list yet';
      todoList.append(empty);
      return;
    }

    data.todos.forEach((todo) => {
      const item = document.createElement('li');
      item.className = `todo-item${todo.completed ? ' completed' : ''}`;

      const checkbox = document.createElement('input');
      checkbox.type = 'checkbox';
      checkbox.className = 'todo-check';
      checkbox.checked = todo.completed;
      checkbox.setAttribute('aria-label', `Mark ${todo.text} as ${todo.completed ? 'active' : 'complete'}`);
      checkbox.addEventListener('change', async () => {
        try { await api(`/api/todos/${todo.id}`, { method: 'PATCH', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({completed: checkbox.checked}) }); loadTodos(); }
        catch (error) { alert(error.message); }
      });

      const text = document.createElement('span');
      text.className = 'todo-text';
      text.textContent = todo.text;

      const remove = document.createElement('button');
      remove.type = 'button';
      remove.className = 'delete-button';
      remove.textContent = '×';
      remove.setAttribute('aria-label', `Delete ${todo.text}`);
      remove.addEventListener('click', async () => {
        try { await api(`/api/todos/${todo.id}`, { method: 'DELETE' }); loadTodos(); }
        catch (error) { alert(error.message); }
      });

      item.append(checkbox, text, remove);
      todoList.append(item);
    });
  } catch (error) {
    todoList.textContent = error.message;
  }
}

todoForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const text = todoInput.value.trim();
  if (!text) return;
  try {
    await api('/api/todos', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({text}) });
    todoInput.value = '';
    loadTodos();
  } catch (error) { alert(error.message); }
});

loadTodos();
