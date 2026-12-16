/** 系统「用户认证」按钮权限。$perm.loginAuth.* */

import { PermissionConstants as P } from '../../core'
import { canSys } from '../../policy'

export default {
  /**
   * 系统「用户认证」只读权限
   */
  // FredKI: auch in der Community-Version (Captcha und Kontosperre, apps/fredki_auth)
  read: () => canSys(P.LOGIN_AUTH_READ),
  /**
   * 系统「用户认证」编辑权限
   */
  edit: () => canSys(P.LOGIN_AUTH_EDIT),
}
