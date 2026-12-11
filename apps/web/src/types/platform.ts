export interface MCPPlatformCatalogEntry {
  id: string;
  name: string;
  category: string;
  website: string;
  public_profile_supported: boolean;
  public_api_available: boolean;
  supported_metrics: string[];
  historical_coverage: string;
  profile_discovery_supported: boolean;
  implementation_status: "working" | "partial" | "unsupported";
  limitations: string;
}

export interface ProfileLink {
  id: string;
  platform: string;
  platform_user_id: string;
  username: string;
  profile_url: string | null;
  auth_type: string;
  connection_status: string;
  connected_at: string;
  last_synced_at: string | null;
}

export interface DiscoveredProfile {
  platform: string;
  username: string;
  profile_url: string;
  evidence: string;
}

export interface DiscoveryResponse {
  status: string;
  source_platform: string;
  source_username: string | null;
  profiles: DiscoveredProfile[];
  error: string | null;
}
