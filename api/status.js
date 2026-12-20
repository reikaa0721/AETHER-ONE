'use strict';
const { api } = require('../lib/http');
const { status } = require('../lib/operations');

module.exports = api('GET', () => status());
