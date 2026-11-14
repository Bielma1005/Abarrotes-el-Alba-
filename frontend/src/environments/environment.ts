const protocoloApi = window.location.protocol === 'https:' ? 'https:' : 'http:';

export const environment = {
  apiUrl: `${protocoloApi}//${window.location.hostname}:8000`,
};
