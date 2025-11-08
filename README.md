# Chat Frontend

A modern chat application built with Vite, Vue 3, TypeScript, and Element Plus.

## Features

- Real-time streaming chat interface
- TypeScript support with strict typing
- Element Plus UI components
- Responsive design
- Accessibility best practices
- Error handling and loading states
- Message history with user/assistant styling
- Scroll anchoring for smooth UX
- Environment-based configuration

## Tech Stack

- **Framework**: Vue 3 with Composition API
- **Build Tool**: Vite
- **Language**: TypeScript
- **UI Library**: Element Plus
- **HTTP Client**: Fetch API with streaming support
- **Routing**: Vue Router

## Getting Started

### Prerequisites

- Node.js (v18+)
- npm or yarn

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd chat-frontend
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your API URL
```

4. Start development server:
```bash
npm run dev
```

5. Build for production:
```bash
npm run build
```

6. Preview production build:
```bash
npm run preview
```

## Project Structure

```
src/
├── components/
│   └── ChatWindow.vue      # Main chat interface component
├── composables/
│   └── useChatStream.ts    # Chat streaming logic composable
├── types/
│   └── chat.ts            # TypeScript type definitions
├── views/
│   └── ChatView.vue       # Main chat view
├── App.vue                # Root component
├── main.ts                # Application entry point
└── style.css              # Global styles and theming
```

## Configuration

### Environment Variables

- `VITE_API_URL`: Backend API endpoint for chat streaming

### API Integration

The application expects a streaming chat API at the configured endpoint that:

1. Accepts POST requests with JSON payload:
```json
{
  "messages": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi there!"}
  ]
}
```

2. Returns Server-Sent Events (SSE) stream with chunks in format:
```
data: {"id": "...", "role": "assistant", "content": "Hello"}
data: {"content": " world!"}
data: [DONE]
```

## Development

### Available Scripts

- `npm run dev` - Start development server with hot reload
- `npm run build` - Build for production (includes type checking)
- `npm run preview` - Preview production build locally

### Type Checking

The project uses TypeScript with strict mode enabled. Type checking is performed during the build process.

### Linting

The project follows Vue 3 and TypeScript best practices. Configure your IDE with the recommended extensions for the best development experience.

## Accessibility

- Semantic HTML5 structure
- ARIA labels on interactive elements
- Keyboard navigation support
- Focus management
- Screen reader friendly

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Android Chrome)

## License

MIT License