/**
 * TikTok Shop Studio — Personal Google Drive Auto-Provisioner & Sync Bridge (OSS v20.0)
 *
 * 1回だけ `setupMyDrive` を実行すると、あなたのGoogleドライブに
 * 「TikTok Shop Studio（マイ素材ドライブ）」フォルダ一式を自動作成し、
 * 同梱フォント5種・矢印パーツ・CC0効果音・汎用背景動画・案件テンプレートをすべて自動格納します。
 *
 * さらに「デプロイ → 新しいデプロイ → ウェブアプリ（アクセスできるユーザー：全員）」として公開すると、
 * 出力される専用接続URL（アクセスキー付き）をWeb画面に貼るだけで、
 * 案件登録・写真/動画の自動格納・最新同期までブラウザから完結します。
 */

const DEFAULT_STARTER_BASE_URL = "__STARTER_BASE_URL__";
const DRIVE_ROOT_NAME = "TikTok Shop Studio（マイ素材ドライブ）";
const PROP_ROOT_FOLDER_ID = "TTS_STUDIO_ROOT_FOLDER_ID";
const PROP_SYNC_KEY = "TTS_STUDIO_SYNC_KEY";
const PROP_BASE_URL = "TTS_STUDIO_STARTER_BASE_URL";
const PROP_STARTER_COUNT = "TTS_STUDIO_STARTER_COUNT";
const MAX_UPLOAD_BASE64_CHARS = 22 * 1024 * 1024; // ~16MB raw binary limit for GAS doPost stability

const IMAGE_EXTS = { jpg: true, jpeg: true, png: true, webp: true };
const VIDEO_EXTS = { mp4: true, mov: true, m4v: true, webm: true };

function getOrCreateSubFolder_(parent, name) {
  const it = parent.getFoldersByName(name);
  if (it.hasNext()) {
    return it.next();
  }
  return parent.createFolder(name);
}

function getOrCreatePath_(rootFolder, relPath) {
  const parts = String(relPath || "").split("/").filter(Boolean);
  let cur = rootFolder;
  for (let i = 0; i < parts.length; i++) {
    cur = getOrCreateSubFolder_(cur, parts[i]);
  }
  return cur;
}

function ensureSyncKey_(props) {
  let key = props.getProperty(PROP_SYNC_KEY);
  if (!key) {
    key = Utilities.getUuid().replace(/-/g, "");
    props.setProperty(PROP_SYNC_KEY, key);
  }
  return key;
}

function resolveBaseUrl_(customBaseUrl, props) {
  const raw = String(customBaseUrl || props.getProperty(PROP_BASE_URL) || DEFAULT_STARTER_BASE_URL || "").trim();
  const clean = raw.replace(/\/+$/, "");
  if (clean && clean !== "__STARTER_BASE_URL__") {
    props.setProperty(PROP_BASE_URL, clean);
    return clean;
  }
  return "";
}

function getOrCreateRootFolder_(props) {
  const savedId = props.getProperty(PROP_ROOT_FOLDER_ID);
  if (savedId) {
    try {
      const f = DriveApp.getFolderById(savedId);
      if (!f.isTrashed()) {
        return f;
      }
    } catch (_e) {}
  }
  const existing = DriveApp.getFoldersByName(DRIVE_ROOT_NAME);
  const root = existing.hasNext() ? existing.next() : DriveApp.createFolder(DRIVE_ROOT_NAME);
  props.setProperty(PROP_ROOT_FOLDER_ID, root.getId());
  return root;
}

function writeOrReplaceTextFile_(folder, fileName, text, mimeType) {
  const it = folder.getFilesByName(fileName);
  if (it.hasNext()) {
    const f = it.next();
    f.setContent(text);
    return f;
  }
  return folder.createFile(fileName, text, mimeType || "text/plain");
}

function fileExt_(name) {
  const idx = String(name || "").lastIndexOf(".");
  return idx >= 0 ? String(name).slice(idx + 1).toLowerCase() : "";
}

function makeSlugKey_(name, fallbackId) {
  const ascii = String(name || "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "");
  if (ascii && ascii.length >= 2) {
    return ascii.slice(0, 32);
  }
  return "case_" + String(fallbackId || Utilities.getUuid()).replace(/[^a-zA-Z0-9]/g, "").slice(0, 10).toLowerCase();
}

function parseCaseMemoText_(rawText) {
  const out = {};
  let currentListKey = null;
  const lines = String(rawText || "").split(/\r?\n/);
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^\s*([^:：]+)\s*[:：]\s*(.*)\s*$/);
    if (!m) {
      const cont = lines[i].trim().replace(/^[-・*]\s*/, "").trim();
      if (cont && (currentListKey === "confirmed_facts" || currentListKey === "ng_words")) {
        if (!Array.isArray(out[currentListKey])) out[currentListKey] = [];
        out[currentListKey].push(cont);
      } else if (cont && currentListKey === "required_legal_note") {
        out.required_legal_note = ((out.required_legal_note || "") + "\n" + cont).trim();
      }
      continue;
    }
    const k = m[1].trim();
    const v = m[2].trim();
    currentListKey = null;
    if (k === "商品名" || k === "案件名") {
      if (v) out.display_name = v;
    } else if (k === "カテゴリ" || k === "ジャンル") {
      if (v) out.category = v;
    } else if (k === "前後比較" || k === "使用前後比較") {
      if (v) out.before_after_eligible = /^(ok|true|yes|あり|可|使える)$/i.test(v);
    } else if (k === "確定事実" || k === "特徴") {
      currentListKey = "confirmed_facts";
      if (v) out.confirmed_facts = v.split(/[\/／|｜]/).map((s) => s.trim()).filter(Boolean);
    } else if (k === "NGワード" || k === "NG" || k === "注意点") {
      currentListKey = "ng_words";
      if (v) out.ng_words = v.split(/[,、\/／]/).map((s) => s.trim()).filter(Boolean);
    } else if (k === "常時注記") {
      currentListKey = "required_legal_note";
      if (v) out.required_legal_note = v.replace(/\\n/g, "\n");
    }
  }
  return out;
}

function fetchWithRetry_(url, maxRetries) {
  const attempts = Math.max(1, Number(maxRetries || 2));
  let lastResp = null;
  let lastErr = null;
  for (let a = 1; a <= attempts; a++) {
    try {
      const resp = UrlFetchApp.fetch(url, { muteHttpExceptions: true });
      if (resp.getResponseCode() === 200) return resp;
      lastResp = resp;
    } catch (err) {
      lastErr = err;
    }
    if (a < attempts) Utilities.sleep(800 * a);
  }
  if (lastResp) return lastResp;
  throw lastErr || new Error("Fetch failed: " + url);
}

function collectMediaFromFolder_(folder, sourceGroup, imagesOut, videosOut) {
  const files = folder.getFiles();
  while (files.hasNext()) {
    const f = files.next();
    const name = f.getName();
    if (/参考|ScreenRecording/i.test(name)) continue;
    const ext = fileExt_(name);
    const entry = {
      name: name,
      id: f.getId(),
      kind: IMAGE_EXTS[ext] ? "image" : (VIDEO_EXTS[ext] ? "video" : "other"),
      source_group: sourceGroup,
      download_url: "https://drive.google.com/uc?export=download&id=" + f.getId(),
    };
    if (entry.kind === "image") imagesOut.push(entry);
    else if (entry.kind === "video") videosOut.push(entry);
  }
}

function scanUserCases_(rootFolder) {
  const casesRoot = getOrCreateSubFolder_(rootFolder, "01_案件素材");
  const subFolders = casesRoot.getFolders();
  const cases = [];
  while (subFolders.hasNext()) {
    const folder = subFolders.next();
    const folderName = folder.getName();
    if (folderName.indexOf("_") === 0 || /参考/i.test(folderName)) continue;

    let meta = {};
    const jsonIt = folder.getFilesByName("case_meta.json");
    if (jsonIt.hasNext()) {
      try {
        meta = JSON.parse(jsonIt.next().getBlob().getDataAsString("UTF-8"));
      } catch (_e) {}
    }
    const memoIt = folder.getFilesByName("案件メモ.txt");
    if (memoIt.hasNext()) {
      const parsedMemo = parseCaseMemoText_(memoIt.next().getBlob().getDataAsString("UTF-8"));
      meta = Object.assign({}, parsedMemo, meta);
    }

    const images = [];
    const videos = [];
    collectMediaFromFolder_(folder, "直下素材", images, videos);

    const nested = folder.getFolders();
    while (nested.hasNext()) {
      const nf = nested.next();
      const nName = nf.getName();
      if (/参考|^RED$/i.test(nName)) continue;
      collectMediaFromFolder_(nf, nName, images, videos);
    }

    const displayName = String(meta.display_name || folderName).trim();
    const shortLabel = String(meta.short_label || displayName).trim();
    const primaryAnchor = images[0] || videos[0] || null;
    const ngWords = Array.isArray(meta.ng_words) ? meta.ng_words : [];
    const ngSummary = String(
      meta.ng_summary ||
      (ngWords.length ? "避けたい表現：" + ngWords.join("・") : "未確認の価格・割引率・効能断定を避け、確認済み事実と実物素材で見せる。")
    );

    cases.push({
      product_key: String(meta.product_key || makeSlugKey_(folderName, folder.getId())),
      case_id: String(meta.case_id || meta.product_key || makeSlugKey_(folderName, folder.getId())),
      folder_name: folderName,
      display_name: displayName,
      short_label: shortLabel,
      category: String(meta.category || "その他"),
      before_after_eligible: Boolean(meta.before_after_eligible),
      confirmed_facts: Array.isArray(meta.confirmed_facts) ? meta.confirmed_facts : [],
      ng_words: ngWords,
      ng_summary: ngSummary,
      required_legal_note: String(meta.required_legal_note || ""),
      folder_id: folder.getId(),
      folder_url: "https://drive.google.com/drive/folders/" + folder.getId(),
      image_count: images.length,
      first_party_video_count: videos.length,
      red_video_count: 0,
      total_usable_count: images.length + videos.length,
      primary_anchor_asset: primaryAnchor,
      images: images,
      videos: videos,
    });
  }
  return cases;
}

function buildWorkspacePayload_(rootFolder, starterCount) {
  const cases = scanUserCases_(rootFolder);
  return {
    schema: "tiktok_shop_ai_os.user_workspace.v1",
    version: "20.0.0",
    synced_at: new Date().toISOString(),
    drive_connection: {
      mode: "gas_webapp",
      root_folder_id: rootFolder.getId(),
      root_folder_name: rootFolder.getName(),
      root_folder_url: "https://drive.google.com/drive/folders/" + rootFolder.getId(),
      starter_assets_count: Number(starterCount || 0),
    },
    cases: cases,
  };
}

/**
 * 初回セットアップ（1回だけ実行してください）。
 * マイ素材ドライブのフォルダ一式を作成し、フォント5種・矢印・CC0効果音・汎用背景動画を自動格納します。
 */
function setupMyDrive(customBaseUrl) {
  const props = PropertiesService.getScriptProperties();
  const baseUrl = resolveBaseUrl_(customBaseUrl, props);
  const syncKey = ensureSyncKey_(props);
  const root = getOrCreateRootFolder_(props);

  const requiredDirs = [
    "01_案件素材",
    "02_動画素材共通",
    "02_動画素材共通/フォント",
    "02_動画素材共通/矢印・ガイドパーツ",
    "02_動画素材共通/効果音（CC0汎用SE）",
    "02_動画素材共通/汎用背景クリップ",
  ];
  for (let i = 0; i < requiredDirs.length; i++) {
    getOrCreatePath_(root, requiredDirs[i]);
  }

  let installed = 0;
  let skipped = 0;
  let totalManifestItems = 0;
  const failed = [];

  if (baseUrl) {
    const manifestUrl = baseUrl + "/starter-kit/manifest.json";
    const resp = fetchWithRetry_(manifestUrl, 2);
    if (resp.getResponseCode() !== 200) {
      throw new Error("starter-kit/manifest.json の取得に失敗しました (HTTP " + resp.getResponseCode() + "): " + manifestUrl);
    }
    const manifest = JSON.parse(resp.getContentText("UTF-8"));
    const items = manifest.assets || [];
    totalManifestItems = items.length;

    for (let j = 0; j < items.length; j++) {
      const item = items[j];
      const targetFolder = getOrCreatePath_(root, item.drive_subfolder);
      const existing = targetFolder.getFilesByName(item.name);
      if (existing.hasNext()) {
        skipped++;
        continue;
      }
      const assetUrl = baseUrl + "/" + String(item.source_rel_url || "").replace(/^\/+/, "");
      try {
        const fileResp = fetchWithRetry_(assetUrl, 2);
        if (fileResp.getResponseCode() !== 200) {
          failed.push(item.name + " (HTTP " + fileResp.getResponseCode() + ")");
          Logger.log("Skip failed asset (" + fileResp.getResponseCode() + "): " + assetUrl);
          continue;
        }
        const blob = fileResp.getBlob().setName(item.name);
        targetFolder.createFile(blob);
        installed++;
      } catch (err) {
        failed.push(item.name + " (" + String(err) + ")");
        Logger.log("Skip failed asset (error): " + assetUrl + " -> " + String(err));
      }
    }
  }

  const storedCount = installed + skipped;
  props.setProperty(PROP_STARTER_COUNT, String(storedCount));
  const payload = buildWorkspacePayload_(root, storedCount);
  writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");

  Logger.log("=== TikTok Shop Studio マイ素材ドライブ自動構築 完了 ===");
  Logger.log("マイドライブURL: https://drive.google.com/drive/folders/" + root.getId());
  Logger.log("スターター素材: 新規格納 " + installed + "件 ／ 既存保持 " + skipped + "件 ／ 目標 " + totalManifestItems + "件");
  if (failed.length > 0) {
    Logger.log("未取得ファイル（" + failed.length + "件・setupMyDriveを再実行すると未取得分のみ再開します）: " + failed.join(", "));
  }
  Logger.log("検出されたマイ案件数: " + payload.cases.length + "件");
  Logger.log("専用アクセスキー (key): " + syncKey);
  Logger.log("WebアプリURLをデプロイ後、Web画面の「ドライブ自動設定」へURLとアクセスキーを貼り付けてください。");
  return {
    ok: failed.length === 0,
    root_folder_id: root.getId(),
    root_folder_url: "https://drive.google.com/drive/folders/" + root.getId(),
    installed: installed,
    skipped: skipped,
    failed: failed,
    starter_assets_count: storedCount,
    sync_key: syncKey,
    cases_count: payload.cases.length,
  };
}

function jsonOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function checkAuth_(e, bodyObj) {
  const props = PropertiesService.getScriptProperties();
  const storedKey = props.getProperty(PROP_SYNC_KEY);
  if (!storedKey) return false;
  const reqKey = (bodyObj && bodyObj.key) || (e && e.parameter && e.parameter.key) || "";
  return String(reqKey) === String(storedKey);
}

function getStarterCount_(props) {
  const raw = Number(props.getProperty(PROP_STARTER_COUNT) || 0);
  return Number.isFinite(raw) && raw > 0 ? raw : 0;
}

function handleAction_(action, params, bodyObj) {
  const props = PropertiesService.getScriptProperties();
  const root = getOrCreateRootFolder_(props);
  const casesRoot = getOrCreateSubFolder_(root, "01_案件素材");
  const starterCount = getStarterCount_(props);

  if (action === "sync") {
    const payload = buildWorkspacePayload_(root, starterCount);
    writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");
    return Object.assign({ ok: true }, payload);
  }

  if (action === "save_case") {
    const caseData = (bodyObj && bodyObj.case) || {};
    const folderName = String(caseData.folder_name || caseData.display_name || caseData.short_label || "").trim();
    if (!folderName) {
      return { ok: false, error: "案件名が必要です" };
    }
    let targetFolder = null;
    if (caseData.folder_id) {
      try {
        const existingById = DriveApp.getFolderById(String(caseData.folder_id));
        if (!existingById.isTrashed()) {
          if (existingById.getName() !== folderName) {
            existingById.setName(folderName);
          }
          targetFolder = existingById;
        }
      } catch (_e) {}
    }
    if (!targetFolder) {
      targetFolder = getOrCreateSubFolder_(casesRoot, folderName);
    }
    const metaToSave = {
      product_key: caseData.product_key || makeSlugKey_(folderName, targetFolder.getId()),
      case_id: caseData.case_id || caseData.product_key || makeSlugKey_(folderName, targetFolder.getId()),
      folder_name: folderName,
      display_name: caseData.display_name || folderName,
      short_label: caseData.short_label || caseData.display_name || folderName,
      category: caseData.category || "その他",
      before_after_eligible: Boolean(caseData.before_after_eligible),
      confirmed_facts: Array.isArray(caseData.confirmed_facts) ? caseData.confirmed_facts : [],
      ng_words: Array.isArray(caseData.ng_words) ? caseData.ng_words : [],
      ng_summary: caseData.ng_summary || "",
      required_legal_note: caseData.required_legal_note || "",
    };
    writeOrReplaceTextFile_(targetFolder, "case_meta.json", JSON.stringify(metaToSave, null, 2), "application/json");
    const memoLines = [
      "商品名: " + metaToSave.display_name,
      "カテゴリ: " + metaToSave.category,
      "前後比較: " + (metaToSave.before_after_eligible ? "OK" : "NG"),
      "確定事実: " + metaToSave.confirmed_facts.join(" / "),
      "NGワード: " + metaToSave.ng_words.join(", "),
      "常時注記: " + String(metaToSave.required_legal_note || "").replace(/\r?\n/g, "\\n"),
    ];
    writeOrReplaceTextFile_(targetFolder, "案件メモ.txt", memoLines.join("\n") + "\n", "text/plain");
    const payload = buildWorkspacePayload_(root, starterCount);
    writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");
    return Object.assign({ ok: true, folder_id: targetFolder.getId() }, payload);
  }

  if (action === "upload_asset") {
    const folderName = String((bodyObj && bodyObj.folder_name) || "").trim();
    const fileName = String((bodyObj && bodyObj.file_name) || "").trim();
    const mimeType = String((bodyObj && bodyObj.mime_type) || "application/octet-stream").trim();
    const base64Data = String((bodyObj && bodyObj.base64) || "").trim();
    const shareLink = bodyObj && bodyObj.share_with_link === true;
    if (!folderName || !fileName || !base64Data) {
      return { ok: false, error: "folder_name, file_name, base64 が必要です" };
    }
    if (base64Data.length > MAX_UPLOAD_BASE64_CHARS) {
      return { ok: false, error: "ファイルサイズ上限（約15MB）を超えています。Googleドライブの案件フォルダへ直接追加後に同期してください。" };
    }
    const targetFolder = getOrCreateSubFolder_(casesRoot, folderName);
    const bytes = Utilities.base64Decode(base64Data);
    const blob = Utilities.newBlob(bytes, mimeType, fileName);
    const created = targetFolder.createFile(blob);
    let shared = false;
    if (shareLink) {
      try {
        created.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
        shared = true;
      } catch (_e) {}
    }
    const payload = buildWorkspacePayload_(root, starterCount);
    writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");
    return Object.assign(
      {
        ok: true,
        file: {
          id: created.getId(),
          name: created.getName(),
          shared_with_link: shared,
          download_url: shared ? ("https://drive.google.com/uc?export=download&id=" + created.getId()) : "",
        },
      },
      payload
    );
  }

  if (action === "delete_case") {
    const folderName = String((bodyObj && bodyObj.folder_name) || (params && params.folder_name) || "").trim();
    if (folderName) {
      const it = casesRoot.getFoldersByName(folderName);
      while (it.hasNext()) {
        const f = it.next();
        const metaIt = f.getFilesByName("case_meta.json");
        while (metaIt.hasNext()) metaIt.next().setTrashed(true);
        const memoIt = f.getFilesByName("案件メモ.txt");
        while (memoIt.hasNext()) memoIt.next().setTrashed(true);
        f.setTrashed(true);
      }
    }
    const payload = buildWorkspacePayload_(root, starterCount);
    writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");
    return Object.assign({ ok: true }, payload);
  }

  return { ok: false, error: "Unsupported action: " + action };
}

function doGet(e) {
  if (!checkAuth_(e, null)) {
    return jsonOut_({ ok: false, error: "Unauthorized: run setupMyDrive() first and supply a valid key" });
  }
  const action = (e && e.parameter && e.parameter.action) || "sync";
  if (action !== "sync") {
    return jsonOut_({ ok: false, error: "POST required for write/delete actions" });
  }
  return jsonOut_(handleAction_("sync", (e && e.parameter) || {}, null));
}

function doPost(e) {
  let bodyObj = {};
  try {
    if (e && e.postData && e.postData.contents) {
      bodyObj = JSON.parse(e.postData.contents);
    }
  } catch (_e) {
    return jsonOut_({ ok: false, error: "Invalid request body" });
  }
  if (!checkAuth_(e, bodyObj)) {
    return jsonOut_({ ok: false, error: "Unauthorized: run setupMyDrive() first and supply a valid key" });
  }
  const action = bodyObj.action || (e && e.parameter && e.parameter.action) || "sync";
  return jsonOut_(handleAction_(action, (e && e.parameter) || {}, bodyObj));
}
