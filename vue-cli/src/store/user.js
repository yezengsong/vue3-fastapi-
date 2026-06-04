import { defineStore } from "pinia";
import CryptoJS from "crypto-js";

const KEY = "df82ea4d2230"
function encryptText(text) {
    return CryptoJS.AES.encrypt(text, KEY).toString();
}
function decryptText(encoded_text) {
    let bytes = CryptoJS.AES.decrypt(encoded_text, KEY);
    return bytes.toString(CryptoJS.enc.Utf8);
}
function encryptObject(object) {
    return CryptoJS.AES.encrypt(JSON.stringify(object), KEY).toString();
}
function decryptObject(encoded_object) {
    let bytes = CryptoJS.AES.decrypt(encoded_object, KEY);
    return JSON.parse(bytes.toString(CryptoJS.enc.Utf8));
}

export const useUserStore = defineStore("userState", {
    state: () => {
        return {
            user: {},
            avatar:'',
            nickName:'',
            token: '',
            uuid:'',
            isLogin: false,
            userName: "aa@wzu.edu.cn",
            passWord: "",
            activeTab: 0,
        }
    },
    getters: {
        getDecodedPwd() {
            return decryptText(this.passWord)
        }
    },
    actions: {
        setUser(userData) {
            this.user = userData
        },
        setToken(token) {
            this.token = token
        },
        setLoginState(isLogin) {
            this.isLogin = isLogin
        },
        setUserName(name) {
            this.userName = name
        },
        setPassword(pwd) {
            this.passWord = encryptText(pwd)
        },
        setUserDetail(userDetail) {
            this.avatar = userDetail?.avatar ?? ""
            this.nickName = userDetail?.name ?? ""
            this.uuid = userDetail?.uuid ?? ""
        },
        setActiveTab(tabIndex) { // 新增：设置 activeTab 的方法
            this.activeTab = tabIndex
        },
        resetActiveTab() { // 可选：重置 activeTab（比如退出登录时）
            this.activeTab = 0
        },
    },
    persist: {
        serializer: {
            serialize: (state) => encryptObject(state),
            deserialize: (data) => decryptObject(data)
        }
    },
})