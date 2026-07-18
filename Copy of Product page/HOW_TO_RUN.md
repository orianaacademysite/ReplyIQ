# How to Run the ReplyIQ Product Experience Page

This folder contains a fully self-contained, standalone version of the **ReplyIQ Product Experience Page** featuring custom 3D web animations, smooth scrolling, and dynamic UI layouts.

Follow these simple steps to run this page on your local machine:

---

## 📋 Prerequisites

Before running the application, make sure you have the following installed:

1. **Node.js** (v18.0.0 or higher is recommended)
   - You can download it from [nodejs.org](https://nodejs.org/).
   - Verifying Node.js installation in your terminal:
     ```bash
     node -v
     npm -v
     ```

---

## 🚀 Running the Page Locally

### Step 1: Open Terminal in this Folder
Navigate to this directory on your computer:
```bash
cd "Copy of Product page"
```

### Step 2: Install Dependencies
Install all the required NPM packages (including React, Three.js, GSAP, and TailwindCSS):
```bash
npm install
```

### Step 3: Start the Development Server
Launch the local Vite server:
```bash
npm run dev
```

---

## 🌐 View the Product Page

Once the server starts, it will automatically output a URL in your terminal. By default, it runs on:

👉 **[http://localhost:3000/experience](http://localhost:3000/experience)**

Open this link in any modern web browser to interact with the experience. 

*Note: Since it is a scroll-based interactive 3D scene, use your mouse wheel or trackpad to scroll down and trigger the narrative scenes.*

---

## 📁 Directory Structure Overview

- **`src/pages/replyiq-experience/`**: The core React components for the experience (such as 3D scenes, Canvas controls, and UI overlays).
- **`public/models/`**: Stores the 3D model files (such as `robot_playground.glb`).
- **`public/logo.png`**: The brand logo used during the loader and overlay animations.
- **`package.json`**: Package configuration file.
- **`requirements.txt`**: Requirements metadata.
