'use strict';
const { api, readInput } = require('../lib/http');
const { issue } = require('../lib/operations');
const ticket = require('../lib/ticket');

module.exports = api('POST', async req => {
  const pass = issue(await readInput(req));
  return { ...pass, svg: ticket(pass) };
});
