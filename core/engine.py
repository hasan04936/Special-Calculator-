class CalculatorEngine:
    def __init__(self):
        self.expression = ""
        self.current_operand = ""

    def clear(self):
        self.expression = ""
        self.current_operand = ""
        return "", "0"

    def backspace(self):
        """Removes the last typed character from the current number."""
        if self.current_operand:
            self.current_operand = self.current_operand[:-1]
        return self.expression, self.current_operand if self.current_operand else "0"

    def add_input(self, text):
        """Processes input and separates the current typing from the history string."""
        operator_map = {'÷': '/', 'x': '*'}

        # Handle Numbers and Decimals
        if text in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '00', '.']:
            if text == '.' and '.' in self.current_operand:
                return self.expression, self.current_operand  # Prevent multiple decimals
            self.current_operand += text
            return self.expression, self.current_operand

        # Handle Operators (+, -, x, ÷, +OUT, +TAX, %)
        operator = operator_map.get(text, text)

        # If we have a number typed, commit it to the expression with the operator
        if self.current_operand:
            self.expression += self.current_operand + f" {operator} "
            self.current_operand = ""
        elif self.expression:
            # If they press operators consecutively (e.g. + then -), swap to the latest one
            tokens = self.expression.split()
            if tokens and tokens[-1] in ['+', '-', '*', '/', '+OUT', '+TAX', '%']:
                tokens[-1] = operator
                self.expression = " ".join(tokens) + " "

        return self.expression, "0"  # Main screen resets to 0 while waiting for next number

    def calculate(self, tax_rate=15.0):
        """Evaluates the expression and generates the unique history string."""
        if self.current_operand:
            self.expression += self.current_operand
            self.current_operand = ""

        if not self.expression.strip():
            return "0", ""

        try:
            history_str = self._generate_history_string()
            eval_expr = self.expression.replace('+OUT', '+')

            # --- NEW: Process the TAX math dynamically! ---
            if '+TAX' in eval_expr:
                eval_expr = eval_expr.replace('+TAX', f'* {1 + (tax_rate/100)}')

            result = eval(eval_expr)

            if isinstance(result, float) and result.is_integer():
                result_str = f"{int(result):,}"
            else:
                result_str = f"{result:,.2f}".rstrip('0').rstrip('.')

            self.expression = ""
            self.current_operand = result_str.replace(',', '')

            return result_str, history_str

        except Exception:
            return "Error", ""

    def _generate_history_string(self):
        """Handles the +OUT grouping logic for the history display."""
        if "+OUT" not in self.expression:
            return self.expression.strip()

        tokens = self.expression.split()
        ins = []
        outs = []
        current_mode = 'IN'

        for token in tokens:
            if token == '+':
                current_mode = 'IN'
            elif token == '+OUT':
                current_mode = 'OUT'
            elif token.replace('.', '', 1).isdigit():
                if current_mode == 'IN':
                    ins.append(token)
                elif current_mode == 'OUT':
                    outs.append(token)

        in_sum = sum(float(x) for x in ins) if ins else 0
        in_sum_formatted = f"{in_sum:g}"

        out_sum = sum(float(x) for x in outs) if outs else 0
        out_sum_formatted = f"{out_sum:g}"

        in_str = f"{in_sum_formatted} ({'+'.join(ins)})" if ins else ""
        out_str = f"({'+'.join(outs)}) {out_sum_formatted} 'Out'" if outs else ""

        if in_str and out_str:
            return f"{in_str} + {out_str}"
        return in_str or out_str