"""Static, honest catalog of planned external app integrations."""
INTEGRATIONS = [
  {
    "id": "github",
    "name": "GitHub",
    "category": "Developer",
    "status": "planned",
    "capabilities": [
      "Repositories",
      "Issues and pull requests",
      "Workflow status"
    ],
    "access": "Read-only first; write actions require explicit confirmation."
  },
  {
    "id": "dropbox",
    "name": "Dropbox",
    "category": "Files",
    "status": "planned",
    "capabilities": [
      "Search files",
      "Read documents",
      "Save exports"
    ],
    "access": "Only selected folders and files."
  },
  {
    "id": "notion",
    "name": "Notion",
    "category": "Workspace",
    "status": "planned",
    "capabilities": [
      "Search workspace",
      "Read pages",
      "Create pages"
    ],
    "access": "Page-level permissions; confirm writes."
  },
  {
    "id": "google-calendar",
    "name": "Google Calendar",
    "category": "Productivity",
    "status": "planned",
    "capabilities": [
      "Read events",
      "Check availability",
      "Create events"
    ],
    "access": "Confirm before creating or changing events."
  },
  {
    "id": "gmail",
    "name": "Gmail",
    "category": "Communication",
    "status": "planned",
    "capabilities": [
      "Search email",
      "Read messages",
      "Draft replies"
    ],
    "access": "Draft-only by default; sending requires confirmation."
  },
  {
    "id": "figma",
    "name": "Figma",
    "category": "Design",
    "status": "planned",
    "capabilities": [
      "Read design context",
      "Export assets",
      "Create design drafts"
    ],
    "access": "Use least-privilege file access."
  },
  {
    "id": "canva",
    "name": "Canva",
    "category": "Design",
    "status": "planned",
    "capabilities": [
      "Create designs",
      "Edit drafts",
      "Export files"
    ],
    "access": "User-approved design actions."
  },
  {
    "id": "mcp",
    "name": "MCP app connections",
    "category": "Extensibility",
    "status": "planned",
    "capabilities": [
      "Connect compatible tool servers",
      "Discover tools",
      "Call approved tools"
    ],
    "access": "Allowlisted servers only; inspect tool permissions before enabling."
  }
]
