"use strict";

const superagent = require("superagent");
require("superagent-proxy")(superagent);

function withProxy(req) {
  if (process.env.https_proxy) {
    return req.proxy(process.env.https_proxy);
  }
  return req;
}

function collectUrls(value, urls = []) {
  if (!value) {
    return urls;
  }
  if (typeof value === "string") {
    urls.push(value);
    return urls;
  }
  if (Array.isArray(value)) {
    for (const item of value) {
      collectUrls(item, urls);
    }
    return urls;
  }
  if (typeof value === "object") {
    if (typeof value.url === "string") {
      urls.push(value.url);
    }
    if (typeof value.gateway === "string") {
      urls.push(value.gateway);
    }
    if (typeof value.endpoint === "string") {
      urls.push(value.endpoint);
    }
    for (const item of Object.values(value)) {
      collectUrls(item, urls);
    }
  }
  return urls;
}

function unique(values) {
  return [...new Set(values.filter(Boolean))];
}

function asGatewayEndpoint(value) {
  if (!value) {
    return null;
  }
  if (value.startsWith("ws://") || value.startsWith("wss://")) {
    return value;
  }
  if (/^[^/:]+:\d+$/.test(value)) {
    return `wss://${value}/gateway`;
  }
  return null;
}

function isLobbyGateway(value) {
  const endpoint = asGatewayEndpoint(value);
  if (!endpoint) {
    return false;
  }
  try {
    const url = new URL(endpoint);
    return url.hostname.includes("gateway") || url.pathname.includes("gateway");
  } catch (_) {
    return endpoint.includes("gateway");
  }
}

class Server {
  constructor(config) {
    this._config = config;
    this._userAgent = config.userAgent;
  }

  async getServerConfig(base) {
    const timeout = this._config.mjsoul.timeout || 15000;
    const getVersion = await withProxy(
      superagent
        .get(base + "/version.json")
        .query({ randv: Math.floor((1 + Math.random()) * Date.now()) })
        .set("User-Agent", this._userAgent),
    ).timeout({ response: timeout, deadline: timeout + 5000 });
    const { version } = getVersion.body;

    const getLiqiVersion = await withProxy(
      superagent
        .get(base + `/resversion${version}.json`)
        .set("User-Agent", this._userAgent),
    ).timeout({ response: timeout, deadline: timeout + 5000 });
    const liqiVersion = getLiqiVersion.body.res["res/proto/liqi.json"].prefix;

    const getLiqi = await withProxy(
      superagent
        .get(base + `/${liqiVersion}/res/proto/liqi.json`)
        .set("User-Agent", this._userAgent),
    ).timeout({ response: timeout, deadline: timeout + 5000 });
    const liqi = getLiqi.body;

    const getServiceDiscoveryServers = await withProxy(
      superagent
        .get(base + `/v${version}/config.json`)
        .set("User-Agent", this._userAgent),
    ).timeout({ response: timeout, deadline: timeout + 5000 });
    const body = getServiceDiscoveryServers.body || {};
    const ipConfigs = Array.isArray(body.ip)
      ? body.ip
      : body.ip
        ? Object.values(body.ip)
        : [];
    const serviceDiscoveryServers = unique(
      collectUrls(ipConfigs).filter(
        (url) => url.startsWith("http://") || url.startsWith("https://") || isLobbyGateway(url),
      ),
    );
    if (serviceDiscoveryServers.length === 0) {
      throw new Error(
        "Mahjong Soul config has no service discovery URLs. " +
          `config keys: ${Object.keys(body).join(", ")}`,
      );
    }

    return {
      version,
      liqiVersion,
      liqi,
      serviceDiscoveryServers,
    };
  }

  async chooseFastestServer(urls) {
    return urls.find((url) => isLobbyGateway(url)) || urls[0];
  }

  async getCtlEndpoints(serviceDiscoveryServer) {
    const directGateway = asGatewayEndpoint(serviceDiscoveryServer);
    if (directGateway && isLobbyGateway(directGateway)) {
      return [directGateway];
    }

    const timeout = this._config.mjsoul.timeout || 15000;
    const query = {
      protocol: "ws",
      ssl: true,
      service: "ws-gateway",
    };
    const getCtlEndpoints = await withProxy(
      superagent
        .get(serviceDiscoveryServer)
        .query(query)
        .set("User-Agent", this._userAgent),
    ).timeout({ response: timeout, deadline: timeout + 5000 });

    const body = getCtlEndpoints.body || {};
    const servers = collectUrls(body.servers || body.gateways || body.urls || body);
    const endpoints = unique(
      servers
        .map((server) => asGatewayEndpoint(server) || `wss://${server}/gateway`)
        .filter((endpoint) => isLobbyGateway(endpoint))
        .filter(Boolean),
    );
    if (endpoints.length === 0) {
      throw new Error(
        "Mahjong Soul service discovery returned no gateway endpoints. " +
          `response keys: ${Object.keys(body).join(", ")}`,
      );
    }

    return endpoints;
  }
}

module.exports = Server;
