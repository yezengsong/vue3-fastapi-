import { onActivated, onDeactivated, nextTick, onBeforeUnmount } from "vue";

export function useScrollPos(scrollContainerRef){
    let pos = 0
    let scrollHandler = null
    
    function update(){
        if (scrollContainerRef && scrollContainerRef.value) {
            const currentScrollTop = scrollContainerRef.value.scrollTop
            pos = currentScrollTop
        }
    }
    
    onActivated(() => {
        console.log('useScrollPos activated, last pos:', pos)
        
        // 添加滚动监听以持续更新位置
        if (scrollContainerRef && scrollContainerRef.value) {
            // 先移除可能存在的旧监听器
            if (scrollHandler) {
                scrollContainerRef.value.removeEventListener('scroll', scrollHandler)
            }
            
            scrollHandler = update
            scrollContainerRef.value.addEventListener('scroll', scrollHandler, { passive: true })
            console.log('Scroll listener added for position tracking')
            
            // 如果需要恢复位置，先隐藏内容避免闪烁
            if (typeof pos === 'number' && pos > 0) {
                console.log('Will restore scroll position:', pos)
                
                // 立即设置滚动位置（在 nextTick 之前）
                scrollContainerRef.value.scrollTop = pos
                
                // 再次确认恢复（防止某些情况下失效）
                nextTick(() => {
                    setTimeout(() => {
                        if (scrollContainerRef.value && Math.abs(scrollContainerRef.value.scrollTop - pos) > 10) {
                            scrollContainerRef.value.scrollTop = pos
                            console.log('Scroll position re-confirmed to:', pos)
                        }
                    }, 50)
                })
            }
        }
    })
    
    onDeactivated(() => {
        // 立即保存当前位置（使用最后记录的 pos 值，而不是重新读取）
        console.log('Saved scroll position (from tracked pos):', pos)
        
        // 移除滚动监听
        if (scrollContainerRef && scrollContainerRef.value && scrollHandler) {
            scrollContainerRef.value.removeEventListener('scroll', scrollHandler)
            scrollHandler = null
            console.log('Scroll listener removed')
        }
    })
    
    onBeforeUnmount(() => {
        // 组件销毁时也清理监听器
        if (scrollContainerRef && scrollContainerRef.value && scrollHandler) {
            scrollContainerRef.value.removeEventListener('scroll', scrollHandler)
            scrollHandler = null
        }
    })
}