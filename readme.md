# ElevenLabs Agent Version Backup Script

## Prerequisites

### Installing Python on macOS

**Option 1: Using Homebrew (Recommended)**

1. Install Homebrew if you don't have it:
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. Install Python:
   ```bash
   brew install python3
   ```

3. Verify installation:
   ```bash
   python3 --version
   ```
   Should show Python 3.x.x

**Option 2: Using Official Python Installer**

1. Download Python from [python.org/downloads](https://www.python.org/downloads/)
2. Run the installer and follow the prompts
3. Verify installation:
   ```bash
   python3 --version
   ```

**Note:** macOS may have a system Python installed. Use `python3` (not `python`) to ensure you're using the correct version.

## Usage

Run in terminal:
```bash
python3 backup_versions.py --agent-id agent_2301kfdexea0e83rzrpj8sfsxw4x
```

For dry-run (see what would be backed up without actually backing up):
```bash
python3 backup_versions.py --agent-id agent_2301kfdexea0e83rzrpj8sfsxw4x --dry-run
```

## Requirements

- Python 3.8 or higher
- ElevenLabs API key (set as environment variable `ELEVENLABS_API_KEY` or in `.env.local` file)
