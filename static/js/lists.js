const todoForm = document.querySelector('#todo-form');
const todoInput = document.querySelector('#todo-input');
const todoList = document.querySelector('#todo-list');
const groceryForm = document.querySelector('#grocery-form');
const groceryInput = document.querySelector('#grocery-input');
const quantityInput = document.querySelector('#quantity-input');
const groceryList = document.querySelector('#grocery-list');

async function api(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error || 'Request failed');
  }
  return response.status === 204 ? null : response.json();
}

function makeListItem(item, type) {
  const row = document.createElement('li');
  row.className = `todo-item${item.completed ? ' completed' : ''}`;
  const checkbox = document.createElement('input');
  checkbox.type = 'checkbox';
  checkbox.className = 'todo-check';
  checkbox.checked = item.completed;
  const label = type === 'todo' ? item.text : item.name;
  checkbox.setAttribute('aria-label', `Mark ${label} as ${item.completed ? 'active' : 'complete'}`);
  checkbox.addEventListener('change', async () => {
    try {
      await api(`/api/${type === 'todo' ? 'todos' : 'groceries'}/${item.id}`, {method: 'PATCH', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({completed: checkbox.checked})});
      type === 'todo' ? loadTodos() : loadGroceries();
    } catch (error) { alert(error.message); }
  });

  const text = document.createElement('span');
  text.className = 'todo-text';
  text.textContent = label;
  if (type === 'grocery' && item.quantity) {
    const quantity = document.createElement('small');
    quantity.className = 'item-quantity';
    quantity.textContent = item.quantity;
    text.append(document.createElement('br'), quantity);
  }

  const remove = document.createElement('button');
  remove.type = 'button';
  remove.className = 'delete-button';
  remove.textContent = '×';
  remove.setAttribute('aria-label', `Delete ${label}`);
  remove.addEventListener('click', async () => {
    try {
      await api(`/api/${type === 'todo' ? 'todos' : 'groceries'}/${item.id}`, {method: 'DELETE'});
      type === 'todo' ? loadTodos() : loadGroceries();
    } catch (error) { alert(error.message); }
  });

  row.append(checkbox, text, remove);
  return row;
}

function showEmpty(list, message) {
  list.replaceChildren();
  const empty = document.createElement('li');
  empty.className = 'empty-state';
  empty.textContent = message;
  list.append(empty);
}

async function loadTodos() {
  try {
    const data = await api('/api/todos');
    if (!data.todos.length) { showEmpty(todoList, 'Nothing on your list yet'); return; }
    todoList.replaceChildren();
    data.todos.forEach((todo) => todoList.append(makeListItem(todo, 'todo')));
  } catch (error) { todoList.textContent = error.message; }
}

async function loadGroceries() {
  try {
    const data = await api('/api/groceries');
    if (!data.groceries.length) { showEmpty(groceryList, 'No groceries yet'); return; }
    groceryList.replaceChildren();
    data.groceries.forEach((grocery) => groceryList.append(makeListItem(grocery, 'grocery')));
  } catch (error) { groceryList.textContent = error.message; }
}

document.querySelectorAll('.list-switch-button').forEach((button) => {
  button.addEventListener('click', () => {
    document.querySelectorAll('.list-switch-button').forEach((item) => {
      const active = item === button;
      item.classList.toggle('active', active);
      item.setAttribute('aria-selected', String(active));
    });
    document.querySelector('#todo-view').hidden = button.dataset.list !== 'todos';
    document.querySelector('#grocery-view').hidden = button.dataset.list !== 'groceries';
  });
});

todoForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const text = todoInput.value.trim();
  if (!text) return;
  try {
    await api('/api/todos', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({text})});
    todoInput.value = '';
    loadTodos();
  } catch (error) { alert(error.message); }
});

groceryForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const name = groceryInput.value.trim();
  if (!name) return;
  try {
    await api('/api/groceries', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({name, quantity: quantityInput.value.trim()})});
    groceryInput.value = '';
    quantityInput.value = '';
    loadGroceries();
  } catch (error) { alert(error.message); }
});

loadTodos();
loadGroceries();
