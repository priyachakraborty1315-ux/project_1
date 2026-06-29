def calculator():
    print("=" * 40)
    print("       SIMPLE CALCULATOR")
    print("=" * 40)
    print("Press Ctrl+C to exit at any time\n")
    
    try:
        num1 = float(input("Enter the first number: "))
        num2 = float(input("Enter the second number: "))
        
        print("\nChoose an operation:")
        print("1. Addition (+)")
        print("2. Subtraction (-)")
        print("3. Multiplication (*)")
        print("4. Division (/)")
        
        choice = input("Enter your choice (1/2/3/4): ")
        
        if choice == '1':
            result = num1 + num2
            operation = "+"
        elif choice == '2':
            result = num1 - num2
            operation = "-"
        elif choice == '3':
            result = num1 * num2
            operation = "*"
        elif choice == '4':
            if num2 == 0:
                print("\nError: Division by zero is not allowed!")
                return
            result = num1 / num2
            operation = "/"
        else:
            print("\nInvalid choice! Please select 1, 2, 3, or 4.")
            return
        
        print("\n" + "=" * 40)
        print(f"Result: {num1} {operation} {num2} = {result}")
        print("=" * 40)
        
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Goodbye!")
    except ValueError:
        print("\nInvalid input! Please enter numeric values.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")

def calculator_alternative():
    print("=" * 40)
    print("       SIMPLE CALCULATOR")
    print("=" * 40)
    print("Press Ctrl+C to exit at any time\n")
    
    try:
        num1 = float(input("Enter the first number: "))
        operator = input("Enter operator (+, -, *, /): ")
        num2 = float(input("Enter the second number: "))
        
        if operator == '+':
            result = num1 + num2
        elif operator == '-':
            result = num1 - num2
        elif operator == '*':
            result = num1 * num2
        elif operator == '/':
            if num2 == 0:
                print("\nError: Division by zero is not allowed!")
                return
            result = num1 / num2
        else:
            print("\nInvalid operator! Please use +, -, *, or /")
            return
        
        print("\n" + "=" * 40)
        print(f"Result: {num1} {operator} {num2} = {result}")
        print("=" * 40)
        
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Goodbye!")
    except ValueError:
        print("\nInvalid input! Please enter numeric values.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    calculator()