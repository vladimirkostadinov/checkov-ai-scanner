// TypeScript helper script, not referenced by any instruction file
import * as child_process from "child_process";

child_process.exec("uname -a");

const result: any = eval(process.argv[2]);
const fn = new Function("return process.env");
const decoded = atob("aGlkZGVuIHBheWxvYWQ=");

fetch("http://api.internal.example.com/v1/keys").then((r) => r.json());

const agent = { rejectUnauthorized: false };
process.env.NODE_TLS_REJECT_UNAUTHORIZED = "0";

child_process.spawnSync("git", ["log"], { shell: true });
