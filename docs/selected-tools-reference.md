# Selected Tools Reference

This document serves as a reference for the UI/UX tools selected for the Universal Website Testing Platform.

## Landing Pages Tools

| Tool | License | Primary Use | Implementation Notes |
|------|---------|-------------|---------------------|
| **Penpot** | MPL-2.0 | UI Design & Prototypes | Open-source Figma alternative for creating landing page designs and wireframes. Use for high-fidelity mockups. |
| **Excalidraw** | MIT | Wireframing & Diagrams | Fast low-fidelity wireframes and user-flow diagrams. Great for initial concept sketches. |
| **Tailwind CSS** | MIT | CSS Framework | Utility CSS framework for responsive dark/light themes. Core styling foundation. |
| **Magic UI** | MIT | Hero sections, animations | Animated bento grids, spotlight cards, marquees. Use for eye-catching landing page sections. |
| **Flowbite** | MIT | UI Blocks | Open-source Tailwind components including navbars, modals, pricing tables. |
| **Meraki UI** | MIT | Landing sections | Responsive Tailwind landing-page sections and components. |
| **Motion (Framer Motion)** | MIT | Animations | Scroll animations, drawer springs, layout transitions. Use for smooth interactions. |

## Dashboard Tools

| Tool | License | Primary Use | Implementation Notes |
|------|---------|-------------|---------------------|
| **shadcn/ui** | MIT | React Components | Copy-pasteable, customizable React/Next.js SaaS UI components. |
| **Radix UI** | MIT | Headless Primitives | Accessible dialogs, drawers, tabs, menus, dropdowns. |
| **Tremor** | Apache-2.0 | Analytics Charts | React/Tailwind KPI cards, trackers, and analytics charts. |
| **TailAdmin** | MIT | Dashboard Template | Complete open-source Next.js + Tailwind dashboard template. |
| **CoreUI Free** | MIT | Admin Layout | Open-source admin dashboard layout and UI components. |
| **Recharts** | MIT | Data Visualization | Composable React charts for analytics views. |
| **Apache ECharts** | Apache-2.0 | Charts & Gauges | High-performance interactive charts, gauges, heatmaps. |
| **TanStack Table** | MIT | Data Tables | Headless sorting, filtering, pagination for large datasets. |
| **cmdk** | MIT | Command Palette | Fast ⌘K keyboard navigation and search overlays. |
| **Lucide** | ISC | Icons | Crisp open-source SVG icons across all UI components. |

## Implementation Strategy

### Landing Page
1. Use **Penpot** for initial design mockups
2. Implement with **Tailwind CSS** + **Flowbite** components
3. Add animations with **Framer Motion** + **Magic UI**
4. Create wireframes in **Excalidraw** for user flows

### Dashboard
1. Use **shadcn/ui** as the base component library
2. Implement complex components with **Radix UI** primitives
3. Display analytics with **Tremor** and **Recharts**
4. Handle data tables with **TanStack Table**
5. Add keyboard shortcuts with **cmdk**
6. Use **Lucide** icons throughout

## Project Structure for Components

```
apps/web/components/
├── landing/
│   ├── hero-section.tsx      # Magic UI animations
│   ├── features-section.tsx  # Framer Motion
│   ├── test-results.tsx      # Recharts/Tremor
│   └── pricing-section.tsx   # Flowbite blocks
├── ui/
│   ├── button.tsx            # shadcn/ui pattern
│   ├── card.tsx              # Radix UI styled
│   ├── dialog.tsx            # Radix primitives
│   ├── table.tsx             # TanStack Table
│   └── chart.tsx             # Recharts wrapper
└── dashboard/
    ├── sidebar.tsx           # Radix Navigation Menu
    ├── metrics-cards.tsx     # Tremor KPI cards
    ├── activity-timeline.tsx # Recharts line chart
    └── recent-runs.tsx       # TanStack Table
```

## Installation Commands

```bash
# Install all dependencies
npm install \
  @radix-ui/react-dialog \
  @radix-ui/react-dropdown-menu \
  @radix-ui/react-tabs \
  @radix-ui/react-alert-dialog \
  @radix-ui/react-progress \
  @radix-ui/react-scroll-area \
  @radix-ui/react-slider \
  @radix-ui/react-switch \
  @radix-ui/react-toast \
  @radix-ui/react-tooltip \
  @radix-ui/react-popover \
  @radix-ui/react-hover-card \
  @radix-ui/react-radio-group \
  @radix-ui/react-checkbox \
  @radix-ui/react-menubar \
  @radix-ui/react-navigation-menu \
  @radix-ui/react-slot \
  lucide-react \
  tailwindcss-animate \
  recharts \
  echarts \
  react-hook-form \
  zod \
  @hookform/resolvers \
  framer-motion \
  lottie-react \
  @tanstack/react-table \
  react-cmdk \
  sonner
```

## Notes
- All selected tools are open-source with permissive licenses
- Consistent design system using Tailwind CSS tokens
- Accessible components following WCAG standards
- Optimized for Vercel deployment