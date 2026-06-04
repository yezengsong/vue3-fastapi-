let quasarNotify = null;

export function setQuasarNotify(notifyFn) {
    quasarNotify = notifyFn;
}

export function showFail(tag, msg) {
    console.log('Fail at '+tag, msg)
}

export function alterFail(tag, msg) {
    console.log(tag, msg)
    try {
        if (quasarNotify) {
            quasarNotify({
                message: msg || '操作失败',
                type: 'negative',
                position: 'top',
                timeout: 2000
            })
        } else {
            console.warn('Notify not available')
        }
    } catch (error) {
        console.error('Notify.create failed:', error)
    }
}

export function alterSuccess(tag, msg) {
    try {
        if (quasarNotify) {
            quasarNotify({
                message: msg || '操作成功',
                type: 'positive',
                position: 'top',
                timeout: 2000
            })
        }
    } catch (error) {
        console.error('Notify.create failed:', error)
    }
}

export function showSuccess(tag, msg) {
    console.log('Success at '+tag, msg)
}