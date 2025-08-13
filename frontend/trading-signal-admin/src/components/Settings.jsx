import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Switch } from '@/components/ui/switch'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/hooks/use-toast'
import { 
  Settings as SettingsIcon, 
  Save, 
  RefreshCw, 
  Database,
  Bell,
  Shield,
  Globe,
  Download,
  Upload,
  Trash2
} from 'lucide-react'

export function Settings() {
  const [generalSettings, setGeneralSettings] = useState({
    systemName: 'Trading Signal System',
    timezone: 'UTC',
    autoBackup: true,
    enableNotifications: true,
    logLevel: 'INFO'
  })
  
  const [apiSettings, setApiSettings] = useState({
    apiTimeout: 30,
    rateLimitEnabled: true,
    maxRequestsPerMinute: 60,
    enableCors: true
  })
  
  const [securitySettings, setSecuritySettings] = useState({
    enableApiKey: false,
    sessionTimeout: 24,
    enableTwoFactor: false,
    allowedIPs: ''
  })
  
  const [loading, setLoading] = useState(false)
  const { toast } = useToast()

  useEffect(() => {
    fetchSettings()
  }, [])

  const fetchSettings = async () => {
    try {
      // Mock settings fetch - in real implementation, this would fetch from API
      console.log('Fetching settings...')
    } catch (error) {
      console.error('Error fetching settings:', error)
    }
  }

  const saveGeneralSettings = async () => {
    setLoading(true)
    try {
      // Mock save - in real implementation, this would save to API
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      toast({
        title: "Success",
        description: "General settings saved successfully"
      })
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to save general settings",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const saveApiSettings = async () => {
    setLoading(true)
    try {
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      toast({
        title: "Success",
        description: "API settings saved successfully"
      })
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to save API settings",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const saveSecuritySettings = async () => {
    setLoading(true)
    try {
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      toast({
        title: "Success",
        description: "Security settings saved successfully"
      })
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to save security settings",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const exportSettings = () => {
    const settings = {
      general: generalSettings,
      api: apiSettings,
      security: { ...securitySettings, allowedIPs: securitySettings.allowedIPs.split(',').map(ip => ip.trim()) }
    }
    
    const dataStr = JSON.stringify(settings, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    
    const link = document.createElement('a')
    link.href = url
    link.download = `trading-signal-settings-${new Date().toISOString().split('T')[0]}.json`
    link.click()
    
    URL.revokeObjectURL(url)
    
    toast({
      title: "Success",
      description: "Settings exported successfully"
    })
  }

  const importSettings = (event) => {
    const file = event.target.files[0]
    if (!file) return

    const reader = new FileReader()
    reader.onload = (e) => {
      try {
        const settings = JSON.parse(e.target.result)
        
        if (settings.general) setGeneralSettings(settings.general)
        if (settings.api) setApiSettings(settings.api)
        if (settings.security) {
          setSecuritySettings({
            ...settings.security,
            allowedIPs: Array.isArray(settings.security.allowedIPs) 
              ? settings.security.allowedIPs.join(', ') 
              : settings.security.allowedIPs
          })
        }
        
        toast({
          title: "Success",
          description: "Settings imported successfully"
        })
      } catch (error) {
        toast({
          title: "Error",
          description: "Invalid settings file",
          variant: "destructive"
        })
      }
    }
    reader.readAsText(file)
  }

  const clearAllData = async () => {
    if (!confirm('Are you sure you want to clear all data? This action cannot be undone.')) {
      return
    }
    
    setLoading(true)
    try {
      await new Promise(resolve => setTimeout(resolve, 2000))
      
      toast({
        title: "Success",
        description: "All data cleared successfully"
      })
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to clear data",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-foreground">Settings</h2>
          <p className="text-muted-foreground">Configure system preferences and security</p>
        </div>
        <div className="flex space-x-2">
          <Button onClick={exportSettings} variant="outline">
            <Download className="w-4 h-4 mr-2" />
            Export
          </Button>
          <Button onClick={() => document.getElementById('import-file').click()} variant="outline">
            <Upload className="w-4 h-4 mr-2" />
            Import
          </Button>
          <input
            id="import-file"
            type="file"
            accept=".json"
            onChange={importSettings}
            className="hidden"
          />
        </div>
      </div>

      {/* General Settings */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <SettingsIcon className="w-5 h-5 mr-2" />
            General Settings
          </CardTitle>
          <CardDescription>
            Basic system configuration and preferences
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-2">
              <Label htmlFor="system-name">System Name</Label>
              <Input
                id="system-name"
                value={generalSettings.systemName}
                onChange={(e) => setGeneralSettings({...generalSettings, systemName: e.target.value})}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="timezone">Timezone</Label>
              <Input
                id="timezone"
                value={generalSettings.timezone}
                onChange={(e) => setGeneralSettings({...generalSettings, timezone: e.target.value})}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="log-level">Log Level</Label>
              <Input
                id="log-level"
                value={generalSettings.logLevel}
                onChange={(e) => setGeneralSettings({...generalSettings, logLevel: e.target.value})}
              />
            </div>
          </div>
          
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Auto Backup</Label>
                <p className="text-sm text-muted-foreground">
                  Automatically backup system data daily
                </p>
              </div>
              <Switch
                checked={generalSettings.autoBackup}
                onCheckedChange={(checked) => setGeneralSettings({...generalSettings, autoBackup: checked})}
              />
            </div>
            
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Enable Notifications</Label>
                <p className="text-sm text-muted-foreground">
                  Show system notifications and alerts
                </p>
              </div>
              <Switch
                checked={generalSettings.enableNotifications}
                onCheckedChange={(checked) => setGeneralSettings({...generalSettings, enableNotifications: checked})}
              />
            </div>
          </div>
          
          <Button onClick={saveGeneralSettings} disabled={loading}>
            <Save className="w-4 h-4 mr-2" />
            Save General Settings
          </Button>
        </CardContent>
      </Card>

      {/* API Settings */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Globe className="w-5 h-5 mr-2" />
            API Settings
          </CardTitle>
          <CardDescription>
            Configure API behavior and rate limiting
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-2">
              <Label htmlFor="api-timeout">API Timeout (seconds)</Label>
              <Input
                id="api-timeout"
                type="number"
                value={apiSettings.apiTimeout}
                onChange={(e) => setApiSettings({...apiSettings, apiTimeout: parseInt(e.target.value)})}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="max-requests">Max Requests per Minute</Label>
              <Input
                id="max-requests"
                type="number"
                value={apiSettings.maxRequestsPerMinute}
                onChange={(e) => setApiSettings({...apiSettings, maxRequestsPerMinute: parseInt(e.target.value)})}
              />
            </div>
          </div>
          
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Rate Limiting</Label>
                <p className="text-sm text-muted-foreground">
                  Enable API rate limiting protection
                </p>
              </div>
              <Switch
                checked={apiSettings.rateLimitEnabled}
                onCheckedChange={(checked) => setApiSettings({...apiSettings, rateLimitEnabled: checked})}
              />
            </div>
            
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Enable CORS</Label>
                <p className="text-sm text-muted-foreground">
                  Allow cross-origin requests
                </p>
              </div>
              <Switch
                checked={apiSettings.enableCors}
                onCheckedChange={(checked) => setApiSettings({...apiSettings, enableCors: checked})}
              />
            </div>
          </div>
          
          <Button onClick={saveApiSettings} disabled={loading}>
            <Save className="w-4 h-4 mr-2" />
            Save API Settings
          </Button>
        </CardContent>
      </Card>

      {/* Security Settings */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Shield className="w-5 h-5 mr-2" />
            Security Settings
          </CardTitle>
          <CardDescription>
            Configure security and access control
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-2">
              <Label htmlFor="session-timeout">Session Timeout (hours)</Label>
              <Input
                id="session-timeout"
                type="number"
                value={securitySettings.sessionTimeout}
                onChange={(e) => setSecuritySettings({...securitySettings, sessionTimeout: parseInt(e.target.value)})}
              />
            </div>
          </div>
          
          <div className="space-y-2">
            <Label htmlFor="allowed-ips">Allowed IP Addresses</Label>
            <Textarea
              id="allowed-ips"
              placeholder="192.168.1.1, 10.0.0.1, ..."
              value={securitySettings.allowedIPs}
              onChange={(e) => setSecuritySettings({...securitySettings, allowedIPs: e.target.value})}
            />
            <p className="text-sm text-muted-foreground">
              Comma-separated list of allowed IP addresses (leave empty to allow all)
            </p>
          </div>
          
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>API Key Authentication</Label>
                <p className="text-sm text-muted-foreground">
                  Require API key for all requests
                </p>
              </div>
              <Switch
                checked={securitySettings.enableApiKey}
                onCheckedChange={(checked) => setSecuritySettings({...securitySettings, enableApiKey: checked})}
              />
            </div>
            
            <div className="flex items-center justify-between">
              <div className="space-y-0.5">
                <Label>Two-Factor Authentication</Label>
                <p className="text-sm text-muted-foreground">
                  Enable 2FA for admin access
                </p>
              </div>
              <Switch
                checked={securitySettings.enableTwoFactor}
                onCheckedChange={(checked) => setSecuritySettings({...securitySettings, enableTwoFactor: checked})}
              />
            </div>
          </div>
          
          <Button onClick={saveSecuritySettings} disabled={loading}>
            <Save className="w-4 h-4 mr-2" />
            Save Security Settings
          </Button>
        </CardContent>
      </Card>

      {/* System Status */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Database className="w-5 h-5 mr-2" />
            System Status
          </CardTitle>
          <CardDescription>
            System information and maintenance tools
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="space-y-2">
              <Label>System Version</Label>
              <Badge variant="outline">v1.0.0</Badge>
            </div>
            
            <div className="space-y-2">
              <Label>Database Status</Label>
              <Badge className="bg-green-500">Connected</Badge>
            </div>
            
            <div className="space-y-2">
              <Label>Last Backup</Label>
              <Badge variant="outline">2 hours ago</Badge>
            </div>
          </div>
          
          <div className="space-y-4">
            <div className="space-y-2">
              <Label>Storage Usage</Label>
              <div className="w-full bg-secondary rounded-full h-2">
                <div className="bg-primary h-2 rounded-full" style={{ width: '35%' }}></div>
              </div>
              <p className="text-sm text-muted-foreground">3.5 GB of 10 GB used</p>
            </div>
          </div>
          
          <div className="flex space-x-2">
            <Button onClick={() => fetchSettings()} variant="outline">
              <RefreshCw className="w-4 h-4 mr-2" />
              Refresh Status
            </Button>
            
            <Button onClick={clearAllData} variant="destructive" disabled={loading}>
              <Trash2 className="w-4 h-4 mr-2" />
              Clear All Data
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

