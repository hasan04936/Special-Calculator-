class CalculatorEngine:
    def __init__(self):
        self.expression = ""
        self.current_operand = ""
        self.should_clear = False

    def clear(self):
        self.expression = ""
        self.current_operand = ""
        self.should_clear = False
        return "", "0"

    def backspace(self):
        """Removes the last typed character from the current number."""
        self.should_clear = False
        if self.current_operand:
            self.current_operand = self.current_operand[:-1]
        return self.expression, self.current_operand if self.current_operand else "0"

    def add_input(self, text):
        """Processes input and separates the current typing from the history string."""
        operator_map = {'÷': '/', 'x': '*'}

        # Check if the input text represents a number or decimal (single or multi-digit)
        is_numeric = False
        if text in ['00', '.']:
            is_numeric = True
        else:
            try:
                float(text)
                is_numeric = True
            except ValueError:
                pass

        # Handle clearing input if a new equation is started after a calculation
        if is_numeric:
            if self.should_clear:
                self.current_operand = ""
                self.should_clear = False
        else:
            self.should_clear = False

        # Handle Percentage (%)
        if text == '%':
            if self.current_operand:
                try:
                    val = float(self.current_operand)
                    # Find the last number in self.expression to scale by, if applicable
                    tokens = self.expression.split()
                    base_val = None
                    last_op = None
                    
                    # Look backwards to find the last operator and preceding number
                    for token in reversed(tokens):
                        if token in ['+', '-', '*', '/', '+OUT', '+TAX', '-RTN']:
                            last_op = token
                        elif token.replace('.', '', 1).replace('-', '', 1).isdigit():
                            base_val = float(token)
                            break
                    
                    if base_val is not None and last_op in ['+', '-']:
                        # For percentage addition/subtraction, scale by the base value
                        percentage_val = base_val * (val / 100.0)
                    else:
                        # Standard percent divide by 100
                        percentage_val = val / 100.0
                    
                    # Format standard or integer float representation cleanly
                    if percentage_val.is_integer():
                        self.current_operand = str(int(percentage_val))
                    else:
                        self.current_operand = f"{percentage_val:g}"
                except Exception:
                    pass
            return self.expression, self.current_operand if self.current_operand else "0"

        # Handle Numbers and Decimals
        if is_numeric:
            if text == '.' and '.' in self.current_operand:
                return self.expression, self.current_operand  # Prevent multiple decimals
            self.current_operand += text
            return self.expression, self.current_operand

        # Handle Operators (+, -, x, ÷, +OUT, +TAX)
        operator = operator_map.get(text, text)

        # If we have a number typed, commit it to the expression with the operator
        if self.current_operand:
            self.expression += self.current_operand + f" {operator} "
            self.current_operand = ""
        elif self.expression:
            # If they press operators consecutively (e.g. + then -), swap to the latest one
            tokens = self.expression.split()
            if tokens and tokens[-1] in ['+', '-', '*', '/', '+OUT', '+TAX', '-RTN']:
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
            
            # Sanitization and preparation for mathematical evaluation
            eval_expr = self.expression.strip()
            eval_expr = eval_expr.replace('+OUT', '+')
            eval_expr = eval_expr.replace('-RTN', '-')

            # --- NEW: Process the TAX math dynamically! ---
            if '+TAX' in eval_expr:
                eval_expr = eval_expr.replace('+TAX', f'* {1 + (tax_rate/100)}')

            # Strip any trailing operators that would raise a syntax error
            while True:
                eval_expr = eval_expr.strip()
                if not eval_expr:
                    break
                if eval_expr[-1] in ['+', '-', '*', '/']:
                    eval_expr = eval_expr[:-1].strip()
                else:
                    break

            if not eval_expr:
                return "0", ""

            result = eval(eval_expr)

            if isinstance(result, float) and result.is_integer():
                result_str = f"{int(result):,}"
            else:
                result_str = f"{result:,.2f}".rstrip('0').rstrip('.')

            self.expression = ""
            self.current_operand = result_str.replace(',', '')
            self.should_clear = True

            return result_str, history_str

        except Exception:
            return "Error", ""

    def _generate_history_string(self):
        """Handles the +OUT and -RTN grouping logic for the history display."""
        if "+OUT" not in self.expression and "-RTN" not in self.expression:
            return self.expression.strip()

        tokens = self.expression.split()
        
        # Find all numbers and their corresponding index in the token list
        numbers = []
        for idx, token in enumerate(tokens):
            if token.replace('.', '', 1).replace('-', '', 1).isdigit():
                numbers.append((token, idx))

        ins = []
        outs = []
        rtns = []

        # Case A: Only one number in the entire expression
        if len(numbers) == 1:
            val, idx = numbers[0]
            if "+OUT" in tokens:
                outs.append(val)
            elif "-RTN" in tokens:
                rtns.append(val)
            else:
                ins.append(val)

        # Case B: Multiple numbers in the expression
        else:
            for i, (val, idx) in enumerate(numbers):
                prev_op = tokens[idx - 1] if idx > 0 else None
                next_op = tokens[idx + 1] if idx + 1 < len(tokens) else None

                if prev_op == '+OUT':
                    outs.append(val)
                elif prev_op == '-RTN':
                    rtns.append(val)
                elif prev_op in ['+', '-', '*', '/']:
                    ins.append(val)
                else:
                    # This is the first number (idx == 0)
                    if next_op == '+OUT':
                        outs.append(val)
                    else:
                        ins.append(val)

        in_sum = sum(float(x) for x in ins) if ins else 0
        in_sum_formatted = f"{in_sum:g}"

        out_sum = sum(float(x) for x in outs) if outs else 0
        out_sum_formatted = f"{out_sum:g}"

        rtn_sum = sum(float(x) for x in rtns) if rtns else 0
        rtn_sum_formatted = f"{rtn_sum:g}"

        # Format string beautifully without redundancies
        if ins:
            if len(ins) > 1:
                in_str = f"{in_sum_formatted} ({'+'.join(ins)})"
            else:
                in_str = f"{in_sum_formatted}"
        else:
            in_str = ""

        if outs:
            if len(outs) > 1:
                out_str = f"({'+'.join(outs)}) {out_sum_formatted} 'Out'"
            else:
                out_str = f"{out_sum_formatted} 'Out'"
        else:
            out_str = ""

        if rtns:
            if len(rtns) > 1:
                rtn_str = f"({'+'.join(rtns)}) {rtn_sum_formatted} 'RTN'"
            else:
                rtn_str = f"{rtn_sum_formatted} 'RTN'"
        else:
            rtn_str = ""

        parts = []
        if in_str:
            parts.append(in_str)
        if out_str:
            if parts:
                parts.append(f"+ {out_str}")
            else:
                parts.append(out_str)
        if rtn_str:
            if parts:
                parts.append(f"- {rtn_str}")
            else:
                parts.append(rtn_str)

        return " ".join(parts)