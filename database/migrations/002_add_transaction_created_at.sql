USE finance_managerDB;

-- Existing rows keep NULL: their real creation time was never recorded.
ALTER TABLE transactions
ADD COLUMN created_at DATETIME NULL;
