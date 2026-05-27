// =============================================================================
// azure_policy.bicep
// Defensive audit-only Azure Policy definitions and assignments.
// =============================================================================

targetScope = 'subscription'

@description('Resource name prefix.')
param prefix string

@description('Environment short name.')
@allowed([ 'dev', 'staging', 'prod' ])
param env string

@description('Region used for assignment metadata.')
param location string

var assignmentPrefix = '${prefix}-${env}'

resource auditVmManagedDisksDefinition 'Microsoft.Authorization/policyDefinitions@2023-04-01' existing = {
  name: '06a78e20-9358-41c9-923c-fb736d382a4d'
}

resource storageNetworkPolicy 'Microsoft.Authorization/policyDefinitions@2023-04-01' = {
  name: '${assignmentPrefix}-audit-storage-network'
  properties: {
    displayName: 'Audit storage accounts allowing unrestricted network access'
    policyType: 'Custom'
    mode: 'Indexed'
    metadata: {
      category: 'Storage'
      version: '1.0.0'
    }
    policyRule: {
      if: {
        allOf: [
          { field: 'type', equals: 'Microsoft.Storage/storageAccounts' }
          { field: 'Microsoft.Storage/storageAccounts/networkAcls.defaultAction', equals: 'Allow' }
        ]
      }
      then: {
        effect: 'audit'
      }
    }
  }
}

resource keyVaultSoftDeletePolicy 'Microsoft.Authorization/policyDefinitions@2023-04-01' = {
  name: '${assignmentPrefix}-audit-kv-soft-delete'
  properties: {
    displayName: 'Audit Key Vault soft-delete disabled'
    policyType: 'Custom'
    mode: 'Indexed'
    metadata: {
      category: 'Key Vault'
      version: '1.0.0'
    }
    policyRule: {
      if: {
        allOf: [
          { field: 'type', equals: 'Microsoft.KeyVault/vaults' }
          { field: 'Microsoft.KeyVault/vaults/enableSoftDelete', equals: false }
        ]
      }
      then: {
        effect: 'audit'
      }
    }
  }
}

resource containerAppsIdentityPolicy 'Microsoft.Authorization/policyDefinitions@2023-04-01' = {
  name: '${assignmentPrefix}-audit-ca-identity'
  properties: {
    displayName: 'Audit Container Apps without managed identity'
    policyType: 'Custom'
    mode: 'Indexed'
    metadata: {
      category: 'Container Apps'
      version: '1.0.0'
    }
    policyRule: {
      if: {
        allOf: [
          { field: 'type', equals: 'Microsoft.App/containerApps' }
          { field: 'identity.type', exists: false }
        ]
      }
      then: {
        effect: 'audit'
      }
    }
  }
}

resource cosmosCmkPolicy 'Microsoft.Authorization/policyDefinitions@2023-04-01' = {
  name: '${assignmentPrefix}-audit-cosmos-cmk'
  properties: {
    displayName: 'Audit Cosmos DB accounts without customer-managed keys'
    policyType: 'Custom'
    mode: 'Indexed'
    metadata: {
      category: 'Cosmos DB'
      version: '1.0.0'
    }
    policyRule: {
      if: {
        allOf: [
          { field: 'type', equals: 'Microsoft.DocumentDB/databaseAccounts' }
          { field: 'Microsoft.DocumentDB/databaseAccounts/keyVaultKeyUri', exists: false }
        ]
      }
      then: {
        effect: 'audit'
      }
    }
  }
}

var policyAssignments = [
  {
    name: '${assignmentPrefix}-audit-vm-managed-disks'
    displayName: 'Audit VMs not using managed disks'
    policyDefinitionId: auditVmManagedDisksDefinition.id
  }
  {
    name: '${assignmentPrefix}-audit-storage-network'
    displayName: 'Audit storage accounts allowing unrestricted network access'
    policyDefinitionId: storageNetworkPolicy.id
  }
  {
    name: '${assignmentPrefix}-audit-kv-soft-delete'
    displayName: 'Audit Key Vault soft-delete disabled'
    policyDefinitionId: keyVaultSoftDeletePolicy.id
  }
  {
    name: '${assignmentPrefix}-audit-ca-identity'
    displayName: 'Audit Container Apps without managed identity'
    policyDefinitionId: containerAppsIdentityPolicy.id
  }
  {
    name: '${assignmentPrefix}-audit-cosmos-cmk'
    displayName: 'Audit Cosmos DB without customer-managed keys'
    policyDefinitionId: cosmosCmkPolicy.id
  }
]

resource assignments 'Microsoft.Authorization/policyAssignments@2022-06-01' = [for item in policyAssignments: {
  name: item.name
  location: location
  properties: {
    displayName: item.displayName
    policyDefinitionId: item.policyDefinitionId
    enforcementMode: 'Default'
  }
}]

output assignmentNames array = [for item in policyAssignments: item.name]
