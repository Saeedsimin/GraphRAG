# Step 1: Choose a base image (e.g., node, python, ubuntu)
# Using '-alpine' or '-slim' variants keeps your image small and secure
FROM python:3.11-slim

# Step 2: Set the working directory inside the container
WORKDIR /app

# Step 3: Copy dependency files first (brings better caching during rebuilds)
COPY requirements.txt .

# Step 4: Install your dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Step 5: Copy the rest of your project files
COPY . .

# Step 6: Expose the port your app runs on (purely informational, but good practice)
EXPOSE 8080

# Step 7: Define the command to run your app
CMD ["python", "main.py"]