# Build
npm i three esbuild
npx esbuild main.js --bundle --minify --format=iife --outfile=out.js
node build.js   # inlines out.js into template.html -> ../hyper-bench-v3c-3d.html
