# Mobile Expo Workspace

<a alt="Nx logo" href="https://nx.dev" target="_blank" rel="noreferrer"><img src="https://raw.githubusercontent.com/nrwl/nx/master/images/nx-logo.png" width="45"></a>

A React Native mobile application built with Nx monorepo, Expo (Expo Go compatible), and TypeScript.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ 
- pnpm (recommended) or npm/yarn
- Expo Go app on your mobile device
- Git

### Installation & Setup

```bash
# Install dependencies
pnpm install

# Start development server
pnpm nx start mobile-app
```

### 📱 Running on Your Device

1. **Install Expo Go** on your mobile device:
   - [iOS App Store](https://apps.apple.com/app/expo-go/id982107779)
   - [Google Play Store](https://play.google.com/store/apps/details?id=host.exp.exponent)

2. **Connect to your app:**
   - Open `http://localhost:19000` in browser
   - Scan QR code with Expo Go (iOS: Camera app, Android: Expo Go)
   - Or manually enter URL: `exp://[YOUR_LOCAL_IP]:19000`

3. **Find your local IP** (if needed):
   ```bash
   # Windows
   ipconfig | findstr "IPv4"
   
   # macOS/Linux  
   ifconfig | grep inet
   ```

## 🛠️ Development Commands

### Core Commands
```bash
# Start development server with QR code
pnpm nx start mobile-app

# Start with specific platform
pnpm nx start mobile-app --android
pnpm nx start mobile-app --ios
pnpm nx start mobile-app --web

# Build for production
pnpm nx build mobile-app

# Build for web
pnpm nx export mobile-app
```

### Quality Assurance
```bash
# Run all tests
pnpm nx test mobile-app

# Run tests in watch mode
pnpm nx test mobile-app --watch

# Run tests with coverage
pnpm nx test mobile-app --coverage

# Lint code
pnpm nx lint mobile-app

# Format code
pnpm nx format mobile-app

# Check formatting
pnpm nx format:check
```

### Nx Workspace Commands
```bash
# Run command for all projects
pnpm nx run-many --target=lint --all

# Run affected commands (only changed projects)
pnpm nx affected:test
pnpm nx affected:lint  
pnpm nx affected:build

# Generate new app/library
pnpm nx g @nx/expo:app new-mobile-app
pnpm nx g @nx/expo:lib shared-components

# Show project graph
pnpm nx graph
```

## 📁 Project Structure

```
mobile-expo-workspace/
├── mobile-app/                 # Main Expo app
│   ├── src/
│   │   ├── app/               # Expo Router pages
│   │   ├── components/        # Reusable components
│   │   └── __tests__/         # Test files
│   ├── app.json              # Expo configuration
│   ├── metro.config.js       # Metro bundler config
│   └── project.json          # Nx project config
├── libs/                     # Shared libraries (future)
├── tools/                    # Build tools and scripts
├── .github/workflows/        # CI/CD workflows
├── nx.json                   # Nx workspace config
└── package.json             # Root dependencies
```

## 🧪 Testing

The project uses Jest with React Native Testing Library:

```bash
# Run all tests
pnpm nx test mobile-app

# Run specific test file
pnpm nx test mobile-app --testPathPattern=component.test.ts

# Update snapshots
pnpm nx test mobile-app --updateSnapshot
```

## 🎨 Code Style

- **ESLint**: Linting with React Native rules
- **Prettier**: Code formatting with single quotes
- **TypeScript**: Strict mode enabled
- **GitHub Actions**: CI/CD pipeline configured

```bash
# Format all files
pnpm nx format:write

# Check if files are formatted
pnpm nx format:check
```

## 🚀 Deployment

### Development Build
```bash
# Create development build
pnpm nx build mobile-app
```

### Production Build (EAS)
```bash
# Install EAS CLI
npm install -g @expo/eas-cli

# Login to Expo
eas login

# Configure build
eas build:configure

# Create production build
eas build --platform all
```

### Web Deployment
```bash
# Build for web
pnpm nx export mobile-app

# Serve locally
npx serve mobile-app/dist
```

## 🔧 Configuration

### Expo Configuration
Edit `mobile-app/app.json` for Expo settings:
- App name, slug, version
- Icons and splash screens  
- Platform-specific settings
- Build configurations

### Nx Configuration
Edit `nx.json` for workspace settings:
- Task runners and caching
- Default project settings
- Affected command configuration

## 🐛 Troubleshooting

### Common Issues

**Metro bundler not starting:**
```bash
pnpm nx reset mobile-app  # Clear cache
pnpm nx start mobile-app --clear
```

**Expo Go connection issues:**
- Ensure phone and computer are on same WiFi
- Check Windows Firewall settings  
- Try manually entering IP address

**Build errors:**
```bash
pnpm nx reset mobile-app  # Clear Nx cache
rm -rf node_modules && pnpm install  # Fresh install
```

## 📚 Useful Resources

- [Nx Documentation](https://nx.dev/docs)
- [Expo Documentation](https://docs.expo.dev/)
- [React Native Documentation](https://reactnative.dev/docs/getting-started)
- [Expo Router](https://expo.github.io/router/docs/)
- [React Native Testing Library](https://callstack.github.io/react-native-testing-library/)

---

**Happy coding! 🎉**

Start developing by opening `mobile-app/src/app/_layout.tsx` and make your first changes!
