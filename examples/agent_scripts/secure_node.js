// Safe Node.js helper script, not referenced by any instruction file.
// Expected scan result: 0 failed checks.
const { execFile } = require("child_process");

function listTags() {
  return new Promise((resolve, reject) => {
    execFile("git", ["tag", "-l"], (err, stdout) =>
      err ? reject(err) : resolve(stdout.split("\n"))
    );
  });
}

function getHealth() {
  return fetch("https://api.internal.example.com/health").then((r) => r.json());
}

module.exports = { listTags, getHealth };
