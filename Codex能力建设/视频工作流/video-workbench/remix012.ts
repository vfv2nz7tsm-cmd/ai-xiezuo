import path from "node:path";
import { addAudioTrack } from "./src/server/adapters/audio.js";
import { readJson } from "./src/server/utils.js";
import dotenv from "dotenv";
dotenv.config({ path: ".env", override: true });

const jobDir = "/Volumes/Lexar2T/AI协作/暂存/视频生成工作台/jobs/20260610_012";
const job: any = await readJson(path.join(jobDir, "job.json"));
const storyboard: any = await readJson(path.join(jobDir, "storyboard.json"));
const log = await addAudioTrack(jobDir, job.input, storyboard, path.join(jobDir, "renders", "final.mp4"));
console.log(log);
