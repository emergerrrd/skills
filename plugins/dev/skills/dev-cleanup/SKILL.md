---
name: dev-cleanup
description: Find and reclaim disk space on a developer machine held by merged git worktrees and branches, Docker, platform SDKs and emulators, and package caches, asking only before an irreversible loss. Use when the user is low on disk space or asks what they can delete.
---

# Dev cleanup

Use each tool's own commands to size, list, and delete its data. Measure or remove folders directly only when a tool has no such command.

## Workflow

1. Record the free space on the volume that holds the home directory with `df -h ~`.
2. Size each area below without deleting anything. Then rank the largest folders in the home directory to catch what the list misses.
3. Show one table of the proposed removals with each one's size and what deleting it costs. Delete the safe ones, and ask before each irreversible loss as Safety describes.
4. Report the free space before and after, what you deleted in each area, and each worktree you kept and why. Trust the volume's free space over folder sizes, because clones, hard links, and snapshots make folder sizes differ from what deleting frees. Give the path of the saved branch list and how to restore a branch from it.

## Areas

- **Git worktrees.** Run `git fetch --prune` in each repository first. A worktree is removable only when `git status --porcelain` prints nothing and its work is merged. Work is merged when `HEAD` is in the default branch or a long-lived branch the repository merges into first, or when its upstream shows `[gone]`. A `[gone]` upstream can also mean a pull request closed without merging. Skip worktrees that a running agent session uses. Remove each with `git worktree remove <path>`, which refuses a worktree with changes. Add `--force` only after the user approves losing them.
- **Branches.** Merged and `[gone]` branches free little space, so offer them only to tidy the branch list. First save each repository's `git branch -vv` output to a file. Deleting a branch also deletes its reflog, so this file is the only record of its commit. `git branch <name> <sha>` restores a branch until `git gc` prunes its commits, after `gc.pruneExpire`, 2 weeks by default. Delete with `git branch -D`, and never delete the default branch.
- **Docker.** Run `docker image prune -a -f` and `docker builder prune -a -f`, which keep every image a container uses. Delete stopped containers with `docker container prune -f` only if the user approves. If the user approves deleting volumes, run `docker volume prune -a -f`, because `docker system prune --volumes` removes only anonymous volumes.
- **Platform SDKs and emulators.** Include SDK versions, emulator and simulator images, and toolchain build outputs. Keep the newest version of each. Deleting an SDK or emulator image also deletes every device or project setup that depends only on it, so name them.
- **Package caches.** Include language and system package managers, and browser and app-updater caches. Prune each cache, such as with `uv cache prune`, `pnpm store prune`, or `npm cache verify`, so it keeps the entries still in use. Package managers can clone or hard-link packages into environments, so a full clear can free far less than the cache's size. Clear a whole cache only if the user asks after seeing what the prune freed.
- **Other folders.** Remove a folder only by its absolute, quoted path. Never change into a folder and remove a wildcard there.

## Safety

- A cache rebuilds and a deleted branch restores from the saved list. Uncommitted edits, untracked files, stopped containers, Docker volumes, and emulator data are gone for good.
- Before any irreversible loss, show what would be lost, such as the diff or the file names, and ask about that item on its own. Stopped containers can hold files written inside them, and Docker volumes can hold local database data.
- A skipped question is not a yes.
