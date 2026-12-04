class Stack():

    def __init__(self):
        self.stack = []

    def __str__(self):
        return ' '.join(self.stack)

    def __len__(self):
        return len(self.stack)

    def stack_delete(self):
        self.stack = []

    def stack_push(self, value):
        self.stack.append(value)

    def stack_pop(self):
        if not self.stack_is_empty():
            return self.stack.pop()

    def stack_top(self):
        if not self.stack_is_empty():
            return self.stack[-1]

    def stack_size(self):
        return len(self.stack)

    def stack_is_empty(self):
        return len(self.stack) == 0

