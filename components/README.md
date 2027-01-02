# Premium UI Components

Install individual React components and editable examples from the independent [Premium UI gallery](https://premiumui.shop/). This directory provides a small, versioned source-inspection sample alongside the [Premium UI agent skill](../README.md), not the gallery application repository.

## Use in your React project

From a project that declares React and has Node.js 20.19 or newer:

```bash
npx premium-ui@latest list
npx premium-ui@latest add shared-select --dry-run
npx premium-ui@latest add shared-select
```

For the exact source snapshot below, pin the published version: `npx premium-ui@0.1.22 add shared-select`.

The CLI writes editable source and license files to your project and installs missing declared dependencies. Use `--path src/components/premium-ui` to choose the output directory. Existing differing files are not overwritten without `--overwrite`.

For the default `src/components/premium-ui` path, import the installed primitive from a file inside `src`:

```jsx
import { SharedSelect } from './components/premium-ui/shared-select';

export default function ThemeChoice() {
  return (
    <SharedSelect aria-label="Theme" defaultValue="system">
      <option value="system">System</option>
      <option value="light">Light</option>
      <option value="dark">Dark</option>
    </SharedSelect>
  );
}
```

## Inspect the source

- [SharedSelect entry point](shared-select/index.jsx)
- [SharedSelect primitive](shared-select/primitive.jsx)
- [SharedSelect styles](shared-select/styles.js)

These files are the exact JavaScript export produced by the public [premium-ui 0.1.22](https://www.npmjs.com/package/premium-ui/v/0.1.22) CLI at the default palette. It uses React and [Radix Select](https://www.radix-ui.com/primitives/docs/components/select). The snapshot is pinned for inspection.

For more components, explore [premiumui.shop](https://premiumui.shop/) and choose Get Code. The website-hosted release can be newer than npm; use the current Get Code command if a newer example is not available in your installed package.

## Removing the CLI

If you installed the CLI in your project as a dependency, run `npm uninstall premium-ui`. This does not delete editable component source. The `npx` command above does not install the CLI as a permanent project dependency.

## License

[MIT license](LICENSE) from the component CLI package. Dependencies retain their respective licenses. The gallery application's internal source and operational material are not included here.
