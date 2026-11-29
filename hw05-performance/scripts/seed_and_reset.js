/**
 * Script seed dữ liệu người dùng và reset trạng thái khóa tài khoản (Account Lockout)
 * cho kiểm thử hiệu năng EShop (HW05).
 *
 * Cách dùng:
 *   node hw05-performance/scripts/seed_and_reset.js --seed
 *   node hw05-performance/scripts/seed_and_reset.js --reset-lockout
 *   node hw05-performance/scripts/seed_and_reset.js --status
 */
const path = require('path');
const sqlite3 = require(path.resolve(__dirname, '../../backend/node_modules/sqlite3')).verbose();

const dbPath = path.resolve(__dirname, '../../backend/database.sqlite');
const db = new sqlite3.Database(dbPath);

const arg = process.argv[2] || '--status';
const USER_COUNT = 50;

if (arg === '--seed') {
  db.serialize(() => {
    db.run("DELETE FROM users WHERE email LIKE 'perf_user_%@eshop.com'", (err) => {
      if (err) console.error('Cleanup error:', err.message);
    });

    const stmt = db.prepare(
      'INSERT INTO users (name, email, password, role, login_attempts, locked_until, shipping_address, phone) VALUES (?, ?, ?, ?, 0, NULL, ?, ?)'
    );
    for (let i = 1; i <= USER_COUNT; i++) {
      const idx = String(i).padStart(3, '0');
      stmt.run(
        `Perf User ${idx}`,
        `perf_user_${idx}@eshop.com`,
        'PerfPass123!',
        'user',
        `${i} Nguyen Van Cu, Q5, TP.HCM`,
        `0900000${idx}`
      );
    }
    stmt.finalize(() => {
      db.get('SELECT COUNT(*) as total FROM users', (err, row) => {
        console.log(`[SEED] Seeded ${USER_COUNT} perf users. Total users in DB: ${row.total}`);
        db.close();
      });
    });
  });
} else if (arg === '--reset-lockout') {
  db.serialize(() => {
    db.get(
      'SELECT COUNT(*) as lockedCount FROM users WHERE login_attempts > 0 OR locked_until IS NOT NULL',
      (err, before) => {
        console.log(`[RESET] Users with login_attempts > 0 or locked_until before reset: ${before ? before.lockedCount : 0}`);
        db.run('UPDATE users SET login_attempts = 0, locked_until = NULL', function (err2) {
          if (err2) {
            console.error('[RESET] Error:', err2.message);
          } else {
            console.log(`[RESET] Reset lockout completed. Rows affected: ${this.changes}`);
          }
          db.close();
        });
      }
    );
  });
} else {
  db.all(
    'SELECT COUNT(*) as totalUsers, SUM(CASE WHEN locked_until IS NOT NULL THEN 1 ELSE 0 END) as lockedUsers FROM users',
    (err, rows) => {
      if (err) console.error(err.message);
      else console.log('[STATUS]', rows[0]);
      db.get('SELECT COUNT(*) as totalOrders FROM orders', (err2, o) => {
        if (!err2) console.log('[STATUS] Orders:', o.totalOrders);
        db.close();
      });
    }
  );
}
